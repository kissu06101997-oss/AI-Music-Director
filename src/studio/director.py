"""Typed proposals and durable, local role dispatch. No model or command interpreter."""

import re
from collections.abc import Callable
from dataclasses import dataclass

from .audio_service import read_json, store_json
from .contracts import decode, encode, make
from .jobs import Queue, spec
from .render import PROFILES
from .score import ensure, fingerprint

ROLES = (
    "Executive Studio Orchestrator",
    "Chief Music Director",
    "Reference Researcher",
    "Spotting Director",
    "Composer",
    "Orchestrator",
    "Conductor",
    "Instrument Supervisors",
    "Virtual Performer Agents",
    "Sound Designer",
    "Foley Director",
    "Foley Performers",
    "Dialogue Editor",
    "Recording Engineer",
    "Mix Engineer",
    "Spatial Audio Director",
    "Mastering Engineer",
    "Musicologist / QA",
    "Originality Auditor",
    "Technical QC Agent",
    "Provenance Agent",
)
SKIPS = {
    3: "no picture",
    9: "no design brief",
    10: "no Foley",
    11: "no Foley",
    12: "no dialogue",
    13: "offline software only",
    15: "stereo only",
}
ENSEMBLES = {
    "western": ["Piano", "Violin", "Cello", "Bass", "Percussion"],
    "hindustani": ["Veena", "Tabla", "Bass", "Synth"],
    "carnatic": ["Veena", "Percussion", "Bass", "Synth"],
    "mixed": list(PROFILES),
}
MOODS = {
    "intimate": 68,
    "hopeful": 82,
    "urgent": 95,
    "sorrow": 62,
    "triumph": 100,
    "suspense": 75,
}


def roles():
    return [
        {
            "role": name,
            "skip": SKIPS.get(i, ""),
            "reviewer": "operator" if i in (0, 1, 17, 18, 19, 20) else ROLES[1],
        }
        for i, name in enumerate(ROLES)
    ]


def fields(obj, required, optional=""):
    keys = set(required.split())
    ensure(
        type(obj) is dict and keys <= obj.keys() <= keys.union(optional.split()),
        "unexpected or missing field",
    )


def integer(n, lo, hi):
    ensure(type(n) is int and lo <= n <= hi, "integer out of bounds")
    return n


def interpret(req):
    fields(req, "schema request seed", "tradition arc bars bpm ensemble contour form")
    ensure(req["schema"] == "brief/1.0", "brief version")
    text = req["request"]
    ensure(isinstance(text, str) and 1 <= len(text.strip()) <= 2048, "request length")
    words = re.findall("[a-z]+", text.lower())
    ensure(
        not set(words) & {"copy", "imitate", "replicate", "clone", "regional"},
        "revise unsupported brief",
    )
    inferred = [t for t in ENSEMBLES if t in words]
    if "indian" in words and not inferred and "tradition" not in req:
        raise ValueError("specify tradition")
    default = "mixed" if len(inferred) > 1 else (inferred or ["western"])[0]
    tradition = req.get("tradition", default)
    ensure(tradition in ENSEMBLES, "unsupported tradition")
    aliases = {
        "sad": "sorrow",
        "quiet": "intimate",
        "hope": "hopeful",
        "tense": "suspense",
        "chase": "urgent",
        "victory": "triumph",
        "joy": "hopeful",
        "dark": "suspense",
    }
    moods = [aliases.get(w, w) for w in words if aliases.get(w, w) in MOODS]
    arc = req.get("arc", moods or ["intimate", "hopeful"])
    ensure(
        type(arc) is list and 1 <= len(arc) <= 4 and all(m in MOODS for m in arc),
        "emotional arc",
    )
    ensemble = req.get("ensemble", ENSEMBLES[tradition])
    ensure(
        type(ensemble) is list
        and len(set(ensemble)) == len(ensemble) > 0
        and set(ensemble) <= PROFILES.keys(),
        "unsupported player",
    )
    bars = integer(req.get("bars", 48), 4, 64)
    ensure(bars % 4 == 0, "complete four-bar phrases required")
    bpm = integer(req.get("bpm", 120 if "urgent" in arc else 96), 60, 156)
    form = req.get("form", "classical" if "classical" in words else "contemporary")
    ensure(form in ("classical", "contemporary"), "form")
    contour = req.get("contour", [])
    ensure(type(contour) is list and len(contour) in (0, 4), "motif contour")
    return {
        "source": fingerprint(text),
        "seed": integer(req["seed"], 0, 2**31 - 1),
        "tradition": tradition,
        "arc": arc,
        "bars": bars,
        "bpm": bpm,
        "ensemble": ensemble,
        "contour": [integer(x, -3, 3) for x in contour],
        "form": form,
        "purpose": "cinematic"
        if set(words) & {"film", "cinematic", "score", "scene"}
        else "instrumental",
        "seconds": round(bars * 240 / bpm, 4),
        "review": "verify inferred fields and unparsed constraints",
    }


def proposals(b):
    size = b["bars"] // 4
    return [
        {
            "name": name,
            "direction": sign,
            "texture": texture,
            "sections": [
                {
                    "first": 1 + i * 4,
                    "mood": b["arc"][i * len(b["arc"]) // size],
                    "function": "resolve"
                    if i == size - 1
                    else "introduce"
                    if i == 0
                    else "return"
                    if i >= size * 3 / 4
                    else "contrast"
                    if i >= size / 2
                    else "develop",
                }
                for i in range(size)
            ],
            "cadence": "tonic",
            "ensemble": b["ensemble"],
        }
        for name, sign, texture in [("rise", 1, "layered"), ("answer", -1, "space")]
    ]


@dataclass(frozen=True)
class Task:
    role: int
    needs: tuple
    operation: Callable


def run_tasks(p, base, key, inputs, tasks):
    """Pure services are supplied by trusted code. Queue stores digests, never prompts."""
    p.need("WRITE_SCORE")
    p._base(base)
    ensure(len(tasks) <= 32 and re.fullmatch("[A-Za-z0-9_-]{1,48}", key), "task budget")
    q = Queue(p)
    prefix = "D" + fingerprint([p.grant.actor, key, base])[:24] + "-"
    names = {prefix + name: name for name in tasks}
    specs = []
    for job, name in names.items():
        task = tasks[name]
        ensure(
            task.role not in SKIPS and all(d in tasks for d in task.needs),
            "role or dependency",
        )
        specs.append(
            spec(
                job,
                [prefix + d for d in task.needs],
                worker="director",
                timeout=90,
                input=make(
                    "jobInput",
                    text=fingerprint([inputs, task.role, name, "director-v1"]),
                ),
            )
        )
    q.submit(base, specs)
    while lease := q.claim(names):
        job = lease["spec"]["id"]
        name = names[job]
        task = tasks[name]
        details = {
            "task": name,
            "role": ROLES[task.role],
            "reviewer": roles()[task.role]["reviewer"],
            "execution": "deterministic",
            "input": lease["spec"]["input"]["text"],
        }
        with p.tx():
            p._emit("direction.assigned", job, details, lease["cause"])
        try:
            jobs = q.jobs()
            deps = {
                d: read_json(p, jobs[prefix + d]["output"]["digest"])
                for d in task.needs
            }
            result = task.operation(**deps)
            ensure(len(encode(result)) <= 8_000_000, "oversized result")
            value = store_json(p, result)
        except Exception:
            # Invalid input or policy failure must not be retried.
            q.cancel(job)
            raise
        q.finish(lease, make("jobOutput", digest=value))
        if q.jobs()[job]["state"] == "done":
            with p.tx():
                p._emit(
                    "direction.completed",
                    job,
                    dict(details, output=value),
                    lease["cause"],
                )
    jobs = q.jobs()
    ensure(
        all(jobs[j]["state"] == "done" for j in names),
        "blocked, cancelled or active task",
    )
    return {name: jobs[j]["output"]["digest"] for j, name in names.items()}


def existing(p, key, request):
    p.need("WRITE_SCORE")
    ensure(re.fullmatch("[A-Za-z0-9_-]{1,48}", key), "request id")
    row = p.db.execute(
        "SELECT hash,result FROM requests WHERE actor=? AND key=?",
        (p.grant.actor, "director:" + key),
    ).fetchone()
    if row:
        ensure(row[0] == request, "request conflict")
        return row[1]


def commit(p, base, key, request, artifacts, event):
    with p.tx():
        prev = existing(p, key, request)
        if prev:
            return prev
        state = p._base(base)
        if event == "mix.evaluated":
            p.need("WRITE_AUDIO")
            p.need("CONTROL_PLUGINS")
        if event in ("direction.revised", "direction.composed"):
            for old in list(state["artifacts"]):
                if old.startswith("master."):
                    del state["artifacts"][old]
        state["artifacts"].update(artifacts)
        rev = p._save(state, "director", "revision.saved")
        p.db.execute(
            "INSERT INTO requests VALUES(?,?,?,?)",
            (p.grant.actor, "director:" + key, request, rev),
        )
        p._emit(event, key, artifacts)
        return rev


def approved(p, base, scope):
    p._base(base)
    row = p.db.execute(
        "SELECT body FROM approvals WHERE rev=? AND scope=?", (base, scope)
    ).fetchone()
    if not row or decode("approval", row[0])["decision"] != "approved":
        raise PermissionError("review required")


def propose(p, base, key, request, origin="rules", *, model_digest=None):
    ensure(origin in ("rules", "host", "local-model"), "origin")
    ensure((origin == "local-model") == bool(model_digest), "model identity")
    token = fingerprint(["propose", base, request, origin, model_digest])
    if prior := existing(p, key, token):
        return prior
    ensure(
        "direction.choice" not in p._base(base)["artifacts"],
        "start a new brief project",
    )
    brief = interpret(request)
    if model_digest:
        brief["modelDigest"] = model_digest
    tasks = {
        "assign": Task(0, (), lambda: roles()),
        "brief": Task(1, ("assign",), lambda assign: dict(brief, origin=origin)),
        "plans": Task(1, ("brief",), lambda brief: proposals(brief)),
    }
    refs = run_tasks(p, base, key, token, tasks)
    return commit(
        p,
        base,
        key,
        token,
        {"direction." + k: v for k, v in refs.items()},
        "direction.proposed",
    )


def document(p, base, name):
    return read_json(p, p.snapshot(base)["artifacts"]["direction." + name])


def plan_scope(p, base, choice):
    return "plan:" + fingerprint(
        [document(p, base, "brief"), document(p, base, "plans")[integer(choice, 0, 1)]]
    )
