"""Single-slot, resumable queue for bounded pure reference jobs."""

import json
import time
from graphlib import TopologicalSorter

from .contracts import check, decode, digest, encode, make
from .store import Project, uid


class Queue:
    def __init__(self, p: Project):
        self.p = p

    def jobs(self):
        self.p.need("READ_PROJECT")
        return {
            k: json.loads(v)
            for k, v in self.p.db.execute("SELECT id,body FROM jobs ORDER BY rowid")
        }

    def _record(self, j, state, event=None):
        key = j["spec"]["id"]
        j["state"] = state
        j["progress"] = 100 if state == "done" else 0
        e = self.p._emit(
            "job." + (event or state),
            key,
            {
                "job": key,
                "attempt": j["attempt"],
                "progress": j["progress"],
                "base": j["base"],
            },
            j.get("cause", key),
        )
        j["cause"] = e["id"]
        self.p.db.execute("INSERT OR REPLACE INTO jobs VALUES(?,?)", (key, encode(j)))

    def submit(self, base, specs):
        self.p.need("WRITE_SCORE")
        with self.p.tx():
            existing = self.jobs()
            graph = {check("job", s)["id"]: s["dependencies"] for s in specs}
            if (
                not specs
                or len(graph) != len(specs)
                or any(
                    set(ds) - graph.keys() - existing.keys() for ds in graph.values()
                )
            ):
                raise ValueError("invalid dependencies")
            tuple(TopologicalSorter(graph).static_order())
            for s in specs:
                key = s["id"]
                if key in existing:
                    old = existing[key]
                    if (
                        old["spec"] != s
                        or old["base"] != base
                        or old["owner"] != self.p.grant.actor
                    ):
                        raise ValueError("key conflict")
                    continue
                self.p._base(base)
                if (
                    s["resources"]["cpu"] > 1
                    or s["resources"]["memoryMB"] > 64
                    or len(encode(s)) > 65536
                ):
                    raise ValueError("resource limit")
                self._record(
                    {
                        "spec": s,
                        "base": base,
                        "owner": self.p.grant.actor,
                        "attempt": 0,
                    },
                    "queued",
                    "created",
                )
            return list(graph)

    def cancel(self, key):
        self.p.need("WRITE_SCORE")
        with self.p.tx():
            j = self.jobs()[key]
            if j["owner"] != self.p.grant.actor:
                raise PermissionError("not owner")
            if j["state"] not in ["queued", "running"]:
                raise ValueError("terminal job")
            self._record(j, "cancelled")

    def _fail(self, j, reason):
        j["error"] = reason
        self.p._emit("error", j["spec"]["id"], {"code": reason}, j["cause"])
        if j["attempt"] <= j["spec"]["retries"] and reason in ["timeout", "worker"]:
            self._record(j, "queued", "retry")
        else:
            self._record(j, "failed")

    def claim(self, reserved=None):
        self.p.need("WRITE_SCORE")
        with self.p.tx():
            jobs = self.jobs()
            for j in jobs.values():
                if j["state"] == "running":
                    if j["deadline"] > time.time():
                        return None
                    self._fail(j, "timeout")
            # Propagate terminal failures even when children were submitted first.
            order = TopologicalSorter(
                {k: j["spec"]["dependencies"] for k, j in jobs.items()}
            )
            for key in order.static_order():
                j = jobs[key]
                if j["state"] != "queued":
                    continue
                s = j["spec"]
                # Only an explicit, same-actor domain runner may execute its closures.
                if reserved is None and s["worker"] == "director":
                    continue
                if reserved is not None and (
                    key not in reserved
                    or j["owner"] != self.p.grant.actor
                    or s["worker"] != "director"
                ):
                    continue
                deps = [jobs[k] for k in s["dependencies"]]
                if j["base"] != self.p.head or any(
                    d["state"] in ["cancelled", "failed"] or d["base"] != j["base"]
                    for d in deps
                ):
                    self._fail(j, "blocked")
                    continue
                if any(d["state"] != "done" for d in deps):
                    continue
                if s["approval"]:
                    row = self.p.db.execute(
                        "SELECT body FROM approvals WHERE rev=? AND scope=?",
                        (j["base"], scope(s)),
                    ).fetchone()
                    if not row:
                        continue
                    if decode("approval", row[0])["decision"] != "approved":
                        self._fail(j, "rejected")
                        continue
                j.update(
                    attempt=j["attempt"] + 1,
                    deadline=time.time() + s["timeout"],
                    lease=uid(),
                )
                self._record(j, "running", "started")
                self.p._emit(
                    "agent.started", s["id"], {"role": s["worker"]}, j["cause"]
                )
                return j
            return None

    def execute(self, j):
        s = j["spec"]
        if s["worker"] == "director":
            raise ValueError("domain runner required")
        text = s["input"]["text"]
        if s["worker"] == "join":
            jobs = self.jobs()
            text = encode(
                [text, *[jobs[k]["output"]["digest"] for k in s["dependencies"]]]
            )
        return make("jobOutput", digest=digest(text.encode()))

    def finish(self, lease, output):
        self.p.need("WRITE_SCORE")
        with self.p.tx():
            key = lease["spec"]["id"]
            j = self.jobs()[key]
            if j["state"] != "running" or j["lease"] != lease["lease"]:
                raise ValueError("stale lease")
            self.p._emit(
                "agent.stopped", key, {"role": j["spec"]["worker"]}, j["cause"]
            )
            if time.time() >= j["deadline"]:
                self._fail(j, "timeout")
            elif j["base"] != self.p.head:
                self._fail(j, "blocked")
            elif output is None:
                self._fail(j, "worker")
            else:
                j["output"] = check("jobOutput", output)
                self._record(j, "done")

    def run(self):
        while j := self.claim():
            try:
                output = self.execute(j)
            except (ValueError, RuntimeError):
                output = None
            self.finish(j, output)
        return self.jobs()


def spec(key, dependencies=None, **kwargs):
    data = {
        "id": key,
        "worker": "join" if dependencies else "digest",
        "dependencies": dependencies or [],
        "input": make("jobInput", text=key),
        "resources": make("resource", cpu=1, memoryMB=64),
        "timeout": 10,
        "retries": 2,
        "approval": False,
    }
    data.update(kwargs)
    return make("job", **data)


def scope(s):
    return "job:" + s["id"] + ":" + digest(encode(s).encode())
