"""R07 deterministic workload and state machine independent of channel allocator."""

from fractions import Fraction as F

from studio.performance import compile_score
from studio.score import CompatibilityError, ensure, fingerprint, note, ratio
from tests.test_music import simple


def point(at, k, v):
    return {"at": ratio(at), "control": k, "value": v}


def stress(i):
    x = simple()
    notes = []
    # Each lane has a first key-off under pedal and an immediate retrigger at pedal lift.
    for j in range(2 + i % 14):
        width = 1 + i % 7
        start = F(j % width, 32)
        v = (500 + 31 * i + j) * (1 if j % 2 else -1)
        controls = [
            point(0, "bend", v),
            point(0, "cc64", 127),
            point(0, "cc1", 20 + j),
            point(F(1, 4), "cc64", 0),
            point(F(1, 2), "cc64", 127),
            point(F(3, 4), "bend", -v),
            point(1, "cc11", i % 100 + 1),
            point(1, "cc1", 64 + j),
            point(1, "bend", v // 2),
            point(F(3, 2), "cc64", 0),
        ]
        notes.append(note("n" + str(j), start, voice=str(j), points=controls))
        notes.append(
            note(
                "r" + str(j),
                start + F(3, 2),
                voice=str(j),
                points=[point(0, "bend", -v), point(1, "cc11", 127 - j)],
            )
        )
    x["parts"][0]["notes"] = notes
    return x


def audit(x, plan):
    notes = {n["id"]: n for n in x["parts"][0]["notes"]}
    assignment = plan["assignments"]
    ensure(
        set(notes) == {a["note"] for a in assignment} and len(notes) == len(assignment),
        "lost note",
    )
    checked = 0
    channels = {a["channel"] for a in assignment}
    for ch in channels:
        rows = [e for e in plan["tracks"][0]["events"] if e[2] == ch]
        expected = [a for a in assignment if a["channel"] == ch]
        held = down = False
        bend = pedal = cc1 = 0
        cc11 = 127
        starts = stops = 0
        last = -1
        for t, k, _, a, b in rows:
            ensure(t >= last, "event order")
            last = t
            if k == "on":
                ensure(not down and not held, "overlapping channel")
                current = expected[starts]
                target = notes[current["note"]]
                ensure(
                    t == round(F(target["onset"]) * 960)
                    and a == target["sounding"]
                    and bend == target["points"][0]["value"],
                    "bend leaked at onset",
                )
                starts += 1
                down = True
            elif k == "off":
                ensure(
                    down and t == expected[stops]["start"] + 960 and a == 60,
                    "off mismatch",
                )
                ensure(
                    bool(pedal) == expected[stops]["note"].startswith("n"),
                    "lost sustain",
                )
                down = False
                held = pedal >= 64
                stops += 1
            elif k == "bend":
                ensure(not held, "bend during held tail")
                bend = a
            elif a == 64:
                pedal = b
                if b < 64:
                    if held:
                        ensure(t == expected[stops - 1]["release"], "early pedal")
                    held = False
            elif a == 1:
                cc1 = b
            elif a == 11:
                cc11 = b
        ensure(
            starts == stops == len(expected)
            and not (held or down or pedal or bend or cc1)
            and cc11 == 127,
            "stuck or dirty channel",
        )
        # Match every explicit point once in chronological order, including at key-off.
        cursor = 0
        for lane in expected:
            for point_ in notes[lane["note"]]["points"]:
                t = lane["start"] + round(F(point_["at"]) * 960)
                control = point_["control"]
                v = point_["value"]
                row = (
                    [t, "bend", ch, v, 0]
                    if control == "bend"
                    else [t, "cc", ch, int(control[2:]), v]
                )
                cursor = rows.index(row, cursor) + 1
                checked += 1
    return checked


def run_stress():
    cases = []
    for i in range(100):
        x = stress(i)
        a, b = compile_score(x), compile_score(x)
        ensure(a == b, "repeat mismatch")
        checked = audit(x, a)
        ensure(audit(x, b) == checked, "audit mismatch")
        cases.append(
            {
                "case": i,
                "notes": len(a["assignments"]),
                "pointsPerPass": checked,
                "sha256": fingerprint(a),
            }
        )
    x = stress(13)
    x["parts"][0]["notes"].append(note("overflow", voice="overflow"))
    try:
        compile_score(x)
    except CompatibilityError as err:
        ensure("exhaustion" in str(err), "wrong error")
        failure = err.report
    else:
        raise AssertionError("silent channel steal")
    return {
        "cases": cases,
        "passes": 2,
        "stuck": 0,
        "bendLeaks": 0,
        "lostEndpoints": 0,
        "exhaustion": failure,
    }
