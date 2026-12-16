"""Local cinematic draft service. No approval authority or release operation."""

from fractions import Fraction

from .audio_service import read_json, store_json
from .cine_data import check_sources, clearance, scope
from .cine_plan import alternatives, brief
from .cine_score import allocate, compile_ensemble, timeline, write_line
from .cine_voices import registry
from .director import (
    Task,
    approved,
    commit,
    document,
    existing,
    integer,
    roles,
    run_tasks,
)
from .music_service import load
from .score import ensure, fingerprint
from .style import screen


def authority(p):
    p.need("READ_PROJECT")
    p.need("WRITE_SCORE")
    if p.grant.artifacts is not None or p.grant.revision is not None:
        raise PermissionError("project-wide draft requires full scope")


def commission(p, base, key, request, choice, sources=(), *, revoked=()):
    authority(p)
    integer(choice, 0, 1)
    caps = registry()
    b = brief(request)
    ensure(set(b["ensemble"]) <= caps.keys(), "unknown player")
    clearance([caps[k] for k in b["ensemble"]], revoked)
    ensure(type(sources) in (list, tuple) and len(sources) <= 8, "reference budget")
    token = fingerprint(["cinema", base, request, choice, sources])
    if previous := existing(p, key, token):
        if sources or revoked:
            reopen(p, previous, revoked)
        return previous
    ensure(not p._base(base)["artifacts"], "fresh project required")
    if sources:
        approved(p, base, "sources:" + fingerprint(sources))
        check_sources(
            [{"id": x["id"], "digest": fingerprint(x)} for x in sources], revoked
        )
    sections = sorted({caps[k]["family"] for k in b["ensemble"]})
    tasks = {
        "assign": Task(0, (), roles),
        "brief": Task(1, ("assign",), lambda assign: b),
        "plans": Task(2, ("brief",), lambda brief: alternatives(brief, sources)),
        "selected": Task(4, ("plans",), lambda plans: plans[choice]),
        "seats": Task(5, ("selected",), lambda selected: allocate(selected, caps)),
        "time": Task(6, ("selected",), lambda selected: timeline(selected)),
        "sections": Task(
            7,
            ("seats",),
            lambda seats: {
                name: [r for r in seats if r["section"] == name] for name in sections
            },
        ),
    }
    for name in sections:
        tasks["play" + name] = Task(
            8,
            ("sections", "selected"),
            lambda sections, selected, f=name: {
                r["seat"]: write_line(selected, r, caps[r["instrument"]])
                for r in sections[f]
            },
        )

    def ensemble(time, seats, **parts):
        lines = {sid: v for section in parts.values() for sid, v in section.items()}
        score = dict(time, parts=[lines[r["seat"]]["line"] for r in seats])
        contacts = {k: v["contacts"] for k, v in lines.items()}
        events = compile_ensemble(score, seats, caps, contacts)
        return {
            "score": store_json(p, score),
            "contacts": store_json(p, contacts),
            "gates": {k: len(v) for k, v in events.items()},
        }

    tasks["ensemble"] = Task(
        17, ("time", "seats", *("play" + k for k in sections)), ensemble
    )
    tasks["audit"] = Task(
        18,
        ("ensemble", "selected"),
        lambda ensemble, selected: screen(
            read_json(p, ensemble["score"]), selected["style"]
        ),
    )
    tasks["ledger"] = Task(
        20,
        ("audit", "seats"),
        lambda audit, seats: {
            "audit": fingerprint(audit),
            "bindings": fingerprint(seats),
            "actor": p.grant.actor,
            "private": True,
        },
    )
    refs = run_tasks(p, base, key, token, tasks)
    output = read_json(p, refs["ensemble"])
    record = {
        "schema": "cinematicSession/1.0",
        "request": request,
        "refs": refs,
        "choice": choice,
        "origin": "operator choice, deterministic draft",
        "score": output["score"],
        "contacts": output["contacts"],
        "audit": refs["audit"],
        "changes": [],
    }
    return commit(
        p,
        base,
        key,
        token,
        {"music": record["score"], "direction.cinema": store_json(p, record)},
        "direction.composed",
    )


def reopen(p, base, revoked=()):
    authority(p)
    rec = document(p, base, "cinema")
    s = load(p, base)
    plan = read_json(p, rec["refs"]["selected"])
    rows = read_json(p, rec["refs"]["seats"])
    caps = registry()
    clearance([caps[r["instrument"]] for r in rows], revoked)
    ensure(
        rec["schema"] == "cinematicSession/1.0" and fingerprint(s) == rec["score"],
        "unreviewed change",
    )
    check_sources(plan["style"]["sources"], revoked)
    audit = screen(s, plan["style"])
    ensure(
        fingerprint(audit) == rec["audit"] and not audit["matches"],
        "stale screen or reference match",
    )
    events = compile_ensemble(s, rows, caps, read_json(p, rec["contacts"]))
    return rec, s, plan, rows, events


def revise(p, base, key, seat, first, last, delta, reason, *, revoked=()):
    authority(p)
    integer(delta, -24, 24)
    ensure(
        delta and isinstance(reason, str) and 0 < len(reason) <= 512,
        "explain nonempty change",
    )
    change = {
        "seat": seat,
        "first": first,
        "last": last,
        "delta": delta,
        "reason": reason,
    }
    token = fingerprint(["cinema-edit", base, change])
    if prev := existing(p, key, token):
        reopen(p, prev, revoked)
        return prev
    artifacts = p._base(base)["artifacts"]
    rec, s, plan, rows, _ = reopen(p, base, revoked)
    a, b = scope(s, first, last)
    for lock in s["locks"]:
        ensure(
            lock["part"] != seat or last < lock["first"] or first > lock["last"],
            "locked",
        )
    targets = [
        n
        for line in s["parts"]
        if line["id"] == seat
        for n in line["notes"]
        if a <= Fraction(n["onset"]) < b
    ]
    ensure(targets, "empty edit")
    for n in targets:
        v = n["velocity"] = integer(n["velocity"] + delta, 1, 127)
        n["dynamic"] = "p" if v < 62 else "mf" if v < 89 else "f"
    compile_ensemble(s, rows, registry(), read_json(p, rec["contacts"]))
    rec.update(
        score=store_json(p, s),
        audit=store_json(p, screen(s, plan["style"])),
        previous=artifacts.get("master.cinema"),
    )
    rec["changes"].append(change)
    return commit(
        p,
        base,
        key,
        token,
        {"music": rec["score"], "direction.cinema": store_json(p, rec)},
        "direction.revised",
    )
