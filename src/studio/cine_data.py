"""Versioned companion records. Only operator-supplied policy and static packs are trusted."""

import re
from copy import deepcopy
from fractions import Fraction as F
from pathlib import Path

from .director import fields, integer
from .score import ensure, fingerprint, measures, ratio
from .timing import musical

PACK = "440300901dfe9275fd84e0b7763af1f8443ae62e"
BANK = Path(".local/cinema")
RATE = 48000


def scope(score, first, last):
    integer(first, 1, score["bars"])
    integer(last, first, score["bars"])
    m = list(measures(score))
    return m[first - 1][1], m[last - 1][2]


def seat(sid, name, role, cap):
    ensure(re.fullmatch(r"S[0-9]{2}", sid) and name == cap["id"], "seat identity")
    ensure(
        role
        in (
            "hook",
            "response",
            "anchor",
            "motor",
            "bed",
            "color",
            "pulse",
            "lift",
            "counter",
            "cycle",
        ),
        "seat role",
    )
    return {
        "schema": "ensembleSeat/1.0",
        "seat": sid,
        "instrument": name,
        "part": sid,
        "role": role,
        "section": cap["family"],
        "binding": fingerprint(cap),
    }


def roster(rows, registry):
    ensure(1 <= len(rows) <= 32, "ensemble size")
    ensure(len({r["seat"] for r in rows}) == len(rows), "duplicate seat")
    for r in rows:
        ensure(r["instrument"] in registry, "instrument unavailable")
        ensure(
            r == seat(r["seat"], r["instrument"], r["role"], registry[r["instrument"]]),
            "binding mismatch",
        )
    return rows


def migrate_style(old):
    ensure(old["schema"] == "style/1.0" and "sources" in old, "unsupported style")
    return {
        "schema": "archivedStyle/1.0",
        "digest": fingerprint(old),
        "original": deepcopy(old),
        "tickResolution": None,
        "rights": "recheck",
        "contacts": None,
    }


def clearance(bindings, revoked):
    for cap in bindings:
        ensure(cap["rights"] in ("original", "VSCO-CC0-" + PACK), "unknown source")
        blocked = {cap["id"], cap["rights"], fingerprint(cap)}
        for z in cap.get("zones", []):
            blocked.update([z["sha"], z["digest"]])
        if blocked.intersection(revoked):
            raise PermissionError("asset revoked")


def contact(n, row, cap, action, effector, position, offset=0):
    return {
        "schema": "performanceContact/1.0",
        "seat": row["seat"],
        "note": n["id"],
        "intent": n["onset"],
        "gesture": action,
        "effector": effector,
        "position": position,
        "offset": offset,
        "binding": fingerprint(cap),
    }


def compile_line(score, line, row, cap, contacts, rate=RATE):
    ensure(
        rate in (44100, 48000)
        and line["id"] == row["part"]
        and line["instrument"] == cap["id"],
        "part mapping",
    )
    ensure(line["notes"] and len(contacts) == len(line["notes"]), "missing contacts")
    last: dict = {}
    held: list = []
    result = []
    tempo = score["tempo"]
    for n, c in zip(line["notes"], contacts, strict=True):
        fields(c, "schema seat note intent gesture effector position offset binding")
        integer(c["position"], 0, 1000)
        integer(c["offset"], 0, 576)
        ensure(
            c
            == contact(
                n, row, cap, c["gesture"], c["effector"], c["position"], c["offset"]
            ),
            "stale contact",
        )
        ensure(
            c["gesture"] in cap["techniques"] and c["effector"] in cap["effectors"],
            "unsupported technique",
        )
        ensure(cap["range"][0] <= n["sounding"] <= cap["range"][1], "out of range")
        t = F(n["onset"])
        intended = musical(t, tempo, rate)
        start = intended + round(F(c["offset"] * rate, RATE))
        stop = musical(t + F(n["duration"]), tempo, rate)
        ensure(start < stop and stop - start <= cap["maxSeconds"] * rate, "gate limit")
        held = [e for e in held if e > start]
        ensure(len(held) < cap["polyphony"], "capacity")
        held.append(stop)
        hand = c["effector"]
        ensure(start >= last.get(hand, 0), "recovery")
        last[hand] = max(
            stop if cap["polyphony"] == 1 else 0,
            start + round(cap["recoveryMs"] * rate / 1000),
        )
        result.append(
            dict(
                c,
                plannedFrame=intended,
                start=start,
                end=stop,
                pitch=n["sounding"],
                velocity=n["velocity"],
                duration=ratio(F(n["duration"])),
                points=n["points"],
            )
        )
    return result


def check_sources(sources, revoked):
    for source in sources:
        if source["id"] in revoked or source["digest"] in revoked:
            raise PermissionError("reference revoked")
