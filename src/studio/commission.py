"""Turn a chosen direction into an immutable, reviewable score and instructions."""

from .arranger import arrange, conduct, theme
from .audio_service import store_json
from .director import (
    Task,
    approved,
    commit,
    document,
    existing,
    integer,
    plan_scope,
    run_tasks,
)
from .players import assemble, capabilities, perform
from .score import ensure, fingerprint
from .style import research, screen


def commission(p, base, key, choice, sources=None, draft=False):
    if sources is None:
        sources = []
    integer(choice, 0, 1)
    token = fingerprint(["compose", base, choice, sources, draft])
    if prior := existing(p, key, token):
        return prior
    state = p._base(base)
    ensure(
        "music" not in state["artifacts"] and "score" not in state["artifacts"],
        "use an empty score project",
    )
    brief = document(p, base, "brief")
    selected = document(p, base, "plans")[choice]
    ids = brief["ensemble"]
    # Only abstract measurements are retained. Operator clears the source set separately.
    profile = research(brief, sources)
    if sources:
        approved(p, base, "sources:" + fingerprint(sources))
    if not draft:
        approved(p, base, plan_scope(p, base, choice))

    def play(name):
        def execute(**kw):
            return perform(name, **kw)

        return Task(8, ("theme", "arrangement", "conductor", "capabilities"), execute)

    tasks = {
        "choice": Task(
            1,
            (),
            lambda: {
                "plan": selected,
                "mode": "draft" if draft else "reviewed",
                "base": base,
            },
        ),
        "research": Task(2, ("choice",), lambda choice: research(brief, sources)),
        "theme": Task(
            4,
            ("choice", "research"),
            lambda choice, research: theme(brief, choice["plan"], research),
        ),
        "arrangement": Task(
            5,
            ("choice", "research", "theme"),
            lambda choice, research, theme: arrange(
                brief, choice["plan"], research, theme
            ),
        ),
        "conductor": Task(
            6, ("arrangement",), lambda arrangement: conduct(arrangement, brief)
        ),
        "capabilities": Task(
            7, ("choice",), lambda choice: capabilities(choice["plan"]["ensemble"])
        ),
        **{name: play(name) for name in ids},
        "score": Task(
            5,
            ("theme", *ids),
            lambda theme, **tracks: assemble(brief, theme, [tracks[k] for k in ids]),
        ),
        "audit": Task(
            18, ("score", "research"), lambda score, research: screen(score, research)
        ),
        "constraints": Task(
            17, ("score", "theme"), lambda score, theme: evaluate(score, theme)
        ),
        "lineage": Task(
            20,
            ("score", "research", "audit", "constraints"),
            lambda **kw: {k: fingerprint(v) for k, v in kw.items()},
        ),
    }
    refs = run_tasks(p, base, key, token, tasks)
    ensure(refs["research"] == fingerprint(profile), "research drift")
    data = {"direction." + k: v for k, v in refs.items()}
    data["music"] = refs["score"]
    return commit(p, base, key, token, data, "direction.composed")


def evaluate(score, theme):
    from fractions import Fraction as F

    from .arranger import THEKA

    issues = []
    notes = {}
    ensure(
        score["tala"] == {"name": theme["cycle"], "cycle": sum(theme["groups"])},
        "tala mismatch",
    )
    ensure(score["sa"] == theme["sa"] == score["drone"] + 12, "tonic mismatch")
    for t in score["parts"]:
        line = t["notes"]
        notes[t["id"]] = len(line)
        if t["instrument"] in ("Cello", "Bass"):
            issues.append({"part": t["id"], "review": "Q3 tuning screen pending"})
        if t["instrument"] == "Veena" and theme["syllables"]:
            swaras = dict(zip(theme["steps"], theme["syllables"], strict=True))
            for n in line:
                ensure(
                    n["swara"] == swaras.get((n["sounding"] - score["sa"]) % 12),
                    "swara mismatch",
                )
                if n["gesture"]:
                    bends = [v for v in n["points"] if v["control"] == "bend"]
                    ensure(
                        n["technique"] == n["gesture"]
                        and bends
                        and bends[-1]["value"] == 0,
                        "ornament endpoint",
                    )
            ensure(
                all((n["sounding"] - score["sa"]) % 12 in theme["steps"] for n in line),
                "pitch outside profile",
            )
            ensure(line[-1]["sounding"] == score["sa"], "cadence")
        if t["instrument"] == "Tabla":
            ensure(theme["cycle"] == "Tintal", "unsupported tabla cycle")
            for n in line:
                at = F(n["onset"])
                if at.denominator == 1:
                    ensure(n["bol"] == THEKA[int(at) % 16], "bol position")
    return {
        "notes": notes,
        "issues": issues,
        "review": "player panel pending",
        "score": fingerprint(score),
    }


def check_render(p, base, score):
    artifacts = p._base(base)["artifacts"]
    ensure("direction.cinema" not in artifacts, "use dedicated cinema renderer")
    if "direction.choice" not in artifacts:
        return
    result = screen(score, document(p, base, "research"))
    ensure(result["score"] == artifacts["direction.score"], "unreviewed score change")
    ensure(
        fingerprint(result) == artifacts["direction.audit"], "stale reference screen"
    )
    if result["references"]:
        approved(p, base, "originality:" + fingerprint(result))


def feedback(p, base, key, change):
    from .director import fields
    from .music_service import load
    from .score import edit

    fields(change, "pid first last technique velocity")
    token = fingerprint(["feedback", base, change])
    if prior := existing(p, key, token):
        return prior
    p._base(base)
    prev = load(p, base)
    ensure(
        fingerprint(prev) == p._base(base)["artifacts"]["direction.score"],
        "stale composition",
    )
    for field in ("first", "last"):
        integer(change[field], 1, prev["bars"])
    integer(change["velocity"], 1, 127)
    proposed = edit(prev, **change)
    # Align written dynamics and rescale existing envelopes to the new sounding gate.
    from fractions import Fraction as F

    from .score import ratio, validate

    old = next(t for t in prev["parts"] if t["id"] == change["pid"])
    edited = next(t for t in proposed["parts"] if t["id"] == change["pid"])
    for a, b in zip(old["notes"], edited["notes"], strict=True):
        if a == b:
            continue
        b["dynamic"] = (
            "p" if b["velocity"] < 62 else "mf" if b["velocity"] < 89 else "f"
        )
        scale = F(
            2 if a["technique"] == "staccato" else 1,
            2 if b["technique"] == "staccato" else 1,
        )
        for point in b["points"]:
            point["at"] = ratio(F(point["at"]) * scale)
    validate(proposed)
    ensure(proposed != prev, "empty change")
    ensure(
        document(p, base, "iterations") < 4
        if "direction.iterations" in p.snapshot(base)["artifacts"]
        else True,
        "revision budget",
    )
    from .performance import compile_score
    from .players import check_line
    from .render import compile_part, profile

    t = next(t for t in proposed["parts"] if t["id"] == change["pid"])
    check_line(t, document(p, base, "capabilities")[t["id"]])
    compile_score(proposed)
    compile_part(proposed, t, 48000, profile(t["instrument"]), "0" * 64)
    review = screen(proposed, document(p, base, "research"))
    count = (
        document(p, base, "iterations")
        if "direction.iterations" in p.snapshot(base)["artifacts"]
        else 0
    )
    artifacts = {
        "music": store_json(p, proposed),
        "direction.score": fingerprint(proposed),
        "direction." + t["id"]: store_json(p, t),
        "direction.audit": store_json(p, review),
        "direction.constraints": store_json(
            p, evaluate(proposed, document(p, base, "theme"))
        ),
        "direction.feedback": store_json(
            p,
            {
                "change": change,
                "base": base,
                "actor": p.grant.actor,
                "reprint": [t["id"], "dependent buses", "master", "QC"],
            },
        ),
        "direction.iterations": store_json(p, count + 1),
    }
    artifacts["direction.lineage"] = store_json(
        p,
        {
            k: artifacts.get(
                "direction." + k, p.snapshot(base)["artifacts"]["direction." + k]
            )
            for k in ("score", "research", "audit", "constraints")
        },
    )
    return commit(p, base, key, token, artifacts, "direction.revised")
