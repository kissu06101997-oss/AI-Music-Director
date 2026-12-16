"""Private production comparisons and constrained corrective proposals."""

import array
import math
from fractions import Fraction as F

from .audio_service import receipt
from .director import document, integer
from .inventory import sha
from .listening import compare, diagnose
from .production import candidate
from .score import ensure, fingerprint
from .store import child
from .timing import musical


def excerpt(p, manifest, name, start, end):
    h = manifest["receipt"]["stems"][name]
    src = child(p.blobs, h)
    ensure(sha(src) == h, "audio changed")
    frames = manifest["mix"]["frames"]
    ensure(
        0 <= start < end <= frames and end - start <= 48000 * 180,
        "excerpt outside limits",
    )
    a = array.array("f")
    with src.open("rb") as f:
        f.seek((start - frames) * 8, 2)
        a.fromfile(f, (end - start) * 2)
    return a


def difference(p, before, after, first, last):
    a, b = [candidate(p, r) for r in (before, after)]
    left, right = [document(p, r, "score") for r in (before, after)]
    ensure(
        {k: v for k, v in left.items() if k != "parts"}
        == {k: v for k, v in right.items() if k != "parts"},
        "incompatible timelines",
    )
    integer(first, 1, left["bars"])
    integer(last, first, left["bars"])
    start, end = [
        musical(F(bar * 4), left["tempo"], 48000) for bar in (first - 1, last)
    ]
    report = compare(a["analysis"], b["analysis"])
    report.update(startFrame=start, endFrame=end, regions={})
    for name in report["changed"]:
        tracks = [next(t for t in s["parts"] if t["id"] == name) for s in (left, right)]

        def outside(t):
            return [n for n in t["notes"] if not first <= int(n["measure"][1:]) <= last]

        old, new = [
            excerpt(p, receipt(p, r), name, start, end) for r in (before, after)
        ]
        deltas = array.array("f", (x - y for x, y in zip(old, new, strict=True)))
        report["regions"][name] = {
            "unchangedNotesOutside": fingerprint(outside(tracks[0]))
            == fingerprint(outside(tracks[1])),
            "differenceRmsDB": round(
                10 * math.log10(max(1e-20, math.sumprod(deltas, deltas) / len(deltas))),
                4,
            ),
            "observations": [
                issue
                for i, ch in enumerate(("L", "R"))
                for issue in diagnose(new[i::2], old[i::2], ch, start)
            ],
        }
    return report


def suggestion(p, base, part, first, last, goal):
    score = document(p, base, "score")
    integer(first, 1, score["bars"])
    integer(last, first, score["bars"])
    ensure(
        goal in ("softer", "stronger", "shorter", "sustain"), "unsupported correction"
    )
    line = [
        n
        for t in score["parts"]
        if t["id"] == part
        for n in t["notes"]
        if first <= int(n["measure"][1:]) <= last
    ]
    ensure(
        line and not any(n["gesture"] or n["bol"] for n in line),
        "specialist edit required",
    )
    available = document(p, base, "capabilities")[part]["techniques"]
    action = {"shorter": "staccato", "sustain": "tenuto"}.get(goal, "normal")
    ensure(action in available, "unsupported performance")
    current = sum(n["velocity"] for n in line) / len(line)
    velocity = min(
        120, max(15, round(current + {"softer": -16, "stronger": 12}.get(goal, 0)))
    )
    return {
        "base": base,
        "noteCount": len(line),
        "goal": goal,
        "previousMeanVelocity": current,
        "proposal": {
            "pid": part,
            "first": first,
            "last": last,
            "velocity": velocity,
            "technique": action,
        },
        "scope": "uniform dynamic and technique, explicit feedback command required",
    }
