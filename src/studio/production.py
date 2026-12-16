"""Versioned stereo candidates. Operator review and private export have separate grants."""

import os
import shutil
from pathlib import Path
from tempfile import TemporaryDirectory

from .audio_service import BUILD, inventory, read_json, receipt, store_file
from .console import BUSES, mix, template
from .director import (
    Task,
    approved,
    commit,
    document,
    existing,
    fields,
    integer,
    run_tasks,
)
from .inventory import sha
from .listening import draft_review
from .mastering import gate, master, tool
from .render import rights_for
from .score import ensure, fingerprint
from .store import child
from .workers import quarantine


def preflight(p, base):
    p.need("WRITE_AUDIO")
    p.need("CONTROL_PLUGINS")
    state = p._base(base)["artifacts"]
    m = receipt(p, base)
    ensure(
        m["score"] == state["direction.score"] == m["provenance"]["score"],
        "score identity",
    )
    ensure(
        m["receipt"]["rate"] == 48000 and m["receipt"]["dropouts"] == 0,
        "unqualified print",
    )
    bindings = read_json(p, m["provenance"]["plans"])
    found = inventory(p)
    for name, row in m["parts"].items():
        ensure(
            found[name]["status"] == "Available"
            and found[name]["key"] == m["inventory"][name],
            "recheck binding",
        )
        ensure(
            bindings[name]["rights"]
            == rights_for(name)
            == m["provenance"]["rights"][name],
            "rights mismatch",
        )
        ensure(
            fingerprint(bindings[name]["patch"])
            == document(p, base, "capabilities")[name]["patch"],
            "patch changed",
        )
        ensure(row["binding"] == bindings[name]["binding"], "stale binding")
    for name in ("ffmpeg", "ffprobe"):
        tool(name)
    return m


def produce(p, base, key, graph=None):
    p.need("WRITE_AUDIO")
    p.need("CONTROL_PLUGINS")
    token = fingerprint(["mix", base, graph])
    if prior := existing(p, key, token):
        return prior
    m = preflight(p, base)
    if graph is None:
        graph = template(m)

    def blend(analysis):
        ensure(analysis["source"] == m["score"], "outdated analysis")
        with TemporaryDirectory(dir=p.path) as folder:
            stage = Path(folder)
            qc = mix(p, m, graph, stage, BUILD, key)
            refs = {bus: store_file(p, stage / (bus + ".wav")) for bus in BUSES}
            return {"console": qc, "files": refs, "graph": graph}

    def finish(blend):
        h = blend["files"]["Premaster"]
        path = child(p.blobs, h)
        ensure(sha(path) == h, "stale premaster")
        with TemporaryDirectory(dir=p.path) as folder:
            stage = Path(folder)
            qc = master(
                path,
                stage,
                blend["console"],
                m,
                m["receipt"]["rights"] == fingerprint(m["provenance"]["rights"]),
                m["receipt"]["provenance"] == fingerprint(m["provenance"]),
            )
            return {"qc": qc, "master": store_file(p, stage / "Master.wav")}

    def verify(finish, blend):
        gate(finish["qc"])
        ensure(
            sha(child(p.blobs, finish["master"])) == finish["master"], "changed master"
        )
        return {
            "qc": fingerprint(finish["qc"]),
            "graph": fingerprint(blend["graph"]),
            "verdict": "technical candidate",
        }

    def assess(verify, analysis):
        actions = list(analysis["recommendations"])
        for part, stats in analysis["parts"].items():
            if stats["rms"] < 0.002:
                actions.append({"part": part, "action": "audition level in context"})
        return {
            "technical": verify["verdict"],
            "corrections": actions,
            "decision": "changes requested" if actions else "ready for listening",
            "humanAcceptance": False,
        }

    def provenance(assess, finish, blend):
        return {
            "sourceRevision": base,
            "print": p.snapshot(base)["artifacts"]["print"],
            "review": fingerprint(assess),
            "graph": fingerprint(blend["graph"]),
            "master": finish["master"],
            "rights": m["receipt"]["rights"],
            "scope": "private candidate",
            "executor": p.grant.actor,
        }

    tasks = {
        "analysis": Task(19, (), lambda: draft_review(p, base)),
        "blend": Task(14, ("analysis",), blend),
        "finish": Task(16, ("blend",), finish),
        "verify": Task(19, ("finish", "blend"), verify),
        "assess": Task(1, ("verify", "analysis"), assess),
        "provenance": Task(20, ("assess", "finish", "blend"), provenance),
    }
    refs = run_tasks(p, base, key, token, tasks)
    console = read_json(p, refs["blend"])
    final = read_json(p, refs["finish"])
    gate(final["qc"])
    ensure(
        console["console"]["worker"]["binary"] not in quarantine(p), "worker quarantine"
    )
    preflight(p, base)
    data = {
        "master." + k: v
        for k, v in {**refs, **console["files"], "Master": final["master"]}.items()
    }
    return commit(p, base, key, token, data, "mix.evaluated")


def candidate(p, base):
    state = p.snapshot(base)["artifacts"]
    info = {
        k: read_json(p, state["master." + k])
        for k in ("provenance", "blend", "finish", "analysis", "assess", "verify")
    }
    source = info["provenance"]
    ensure(
        source["print"] == state["print"]
        and info["analysis"]["source"] == state["music"],
        "stale mix",
    )
    ensure(
        info["finish"]["master"] == state["master.Master"] == source["master"],
        "master identity",
    )
    gate(info["finish"]["qc"])
    return info


def review_scope(p, base):
    return "candidate:" + fingerprint(candidate(p, base))


def annotate(p, base, item):
    fields(item, "role firstFrame lastFrame rating issue")
    p.need("APPROVE_REVISION")
    if not p.grant.human:
        raise PermissionError("human only")
    info = candidate(p, base)
    ensure(
        item["role"] in ("owner", "engineer", "player")
        and item["issue"]
        in ("timing", "tuning", "balance", "phrasing", "noise", "technique", "none"),
        "review fields",
    )
    first = integer(item["firstFrame"], 0, info["finish"]["qc"]["frames"] - 1)
    integer(item["lastFrame"], first + 1, info["finish"]["qc"]["frames"])
    integer(item["rating"], 1, 5)
    with p.tx():
        p._base(base)
        return p._emit(
            "direction.reviewed", base, dict(item, candidate=info["finish"]["master"])
        )


def export_candidate(p, base):
    p.need("EXPORT_FILES")
    preflight(p, base)
    data = candidate(p, base)
    scope = review_scope(p, base)
    approved(p, base, scope)
    ensure(
        data["assess"]["decision"] == "ready for listening", "open corrective request"
    )
    src = child(p.blobs, data["finish"]["master"])
    ensure(sha(src) == data["finish"]["master"], "master changed")
    root = child(p.path, "exports")
    root.mkdir(exist_ok=True)
    dest = child(root, "candidate-" + base)
    with TemporaryDirectory(dir=root) as temp:
        out = Path(temp) / "prepared"
        out.mkdir()
        shutil.copyfile(src, out / "Master.wav")
        ensure(sha(out / "Master.wav") == data["finish"]["master"], "copy verification")
        from .contracts import encode

        (out / "manifest.json").write_text(encode(data), encoding="utf-8")
        with p.tx():
            approved(p, base, scope)
            p.need("EXPORT_FILES")
            ensure(not dest.exists(), "destination exists")
            os.rename(out, dest)
    return str(dest)
