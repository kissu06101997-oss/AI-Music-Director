"""Pure compilation. No partial stream escapes a failed allocation."""

from fractions import Fraction as F

from .score import CompatibilityError, ensure, fingerprint, report, validate
from .timing import ticks

CHANNELS = tuple(i for i in range(16) if i != 9)
PPQ = 960
RESET = {1: 0, 11: 127, 64: 0}


def cleanup(channels):
    return [
        [kind, ch, a, b]
        for ch in sorted(set(channels))
        for kind, a, b in [
            ("cc", 64, 0),
            ("cc", 123, 0),
            ("cc", 120, 0),
            ("bend", 0, 0),
            ("cc", 1, 0),
            ("cc", 11, 127),
        ]
    ]


def spans(part):
    active: dict = {}
    for n in sorted(part["notes"], key=lambda n: (F(n["onset"]), n["id"])):
        if n["written"] is None:
            continue
        key = (n["voice"], n["sounding"])
        if n["tie"] in ("stop", "continue"):
            head = active[key]
            if n["points"] or n["cents"] != head["cents"]:
                raise CompatibilityError("independent expression on tie continuation")
        else:
            head = n
        if n["tie"] in ("start", "continue"):
            active[key] = head
        else:
            active.pop(key, None)
            yield head, F(n["onset"]) + F(n["duration"])


def bend(cents, value=0):
    result = round(F(cents * 8192, 200)) + value
    if not -8192 <= result <= 8191:
        raise CompatibilityError("bend outside two semitones")
    return result


def render(n, end, ch):
    start = F(n["onset"])
    on, off = ticks(start), ticks(end)
    if off <= on:
        raise CompatibilityError("subtick note")
    # rank 0 setup, 1 initial points, 2 attack, 3 endpoints, 4 release, 5 reset
    events = []

    def put(t, rank, k, a, b=0):
        events.append((t, rank, [t, k, ch, a, b]))

    for cc, v in [(101, 0), (100, 0), (6, 2), (38, 0), (101, 127), (100, 127)]:
        put(on, 0, "cc", cc, v)
    put(on, 0, "bend", bend(n["cents"]))
    for cc, v in RESET.items():
        put(on, 0, "cc", cc, v)
    put(on, 2, "on", n["sounding"], n["velocity"])
    put(off, 4, "off", n["sounding"])
    release = off
    pedal = False
    for point in sorted(n["points"], key=lambda x: F(x["at"])):
        t = ticks(start + F(point["at"]))
        rank = 1 if t == on else 3
        k, v = point["control"], point["value"]
        if k == "bend":
            put(t, rank, "bend", bend(n["cents"], v))
        else:
            cc = int(k[2:])
            if cc == 64:
                if t > off and (not pedal or v >= 64):
                    raise CompatibilityError("sustain after release")
                pedal = v >= 64
                release = max(release, t)
            put(t, rank, "cc", cc, v)
    if pedal:
        raise CompatibilityError("unterminated sustain")
    for cc, v in RESET.items():
        put(release, 5, "cc", cc, v)
    put(release, 5, "bend", 0)
    events.sort(key=lambda e: e[:2])
    return release, [e[2] for e in events]


def compile_score(s, cancelled=lambda: False):
    validate(s)
    pool: dict = {}
    tracks = []
    semantic = []
    assignments = []
    for p in s["parts"]:
        track = []
        for n in p["notes"]:
            if n["written"]:
                for kind, t in [
                    ("start", F(n["onset"])),
                    ("stop", F(n["onset"]) + F(n["duration"])),
                ]:
                    semantic.append(
                        {
                            "tick": ticks(t),
                            "part": p["id"],
                            "note": n["id"],
                            "action": kind,
                            "technique": n["technique"],
                            "dynamic": n["dynamic"],
                            "gesture": n["gesture"],
                            "bol": n["bol"],
                        }
                    )
        for n, end in sorted(
            spans(p), key=lambda pair: (F(pair[0]["onset"]), pair[0]["id"])
        ):
            if cancelled():
                raise CompatibilityError("cancelled")
            on = ticks(F(n["onset"]))
            # Avoid cross-track same-tick ordering dependencies.
            free = [
                ch
                for ch in CHANNELS
                if ch in pool and pool[ch][0] == p["id"] and pool[ch][1] <= on
            ]
            ch = next(iter(free), None)
            if ch is None:
                ch = next((c for c in CHANNELS if c not in pool), None)
            if ch is None:
                raise CompatibilityError(
                    "channel exhaustion: 15 independent melodic channels"
                )
            release, events = render(n, end, ch)
            pool[ch] = (p["id"], release)
            track.extend(events)
            assignments.append(
                {
                    "part": p["id"],
                    "note": n["id"],
                    "channel": ch,
                    "start": on,
                    "off": ticks(end),
                    "release": release,
                }
            )
        track.sort(key=lambda e: e[0])
        tracks.append({"name": p["name"], "events": track})
    semantic.sort(
        key=lambda e: (e["tick"], e["action"] == "start", e["part"], e["note"])
    )
    return {
        "tracks": tracks,
        "semantic": semantic,
        "assignments": assignments,
        "cleanup": cleanup(pool),
    }


def bind(s, pid, manifest):
    before = fingerprint(s)
    plan = compile_score(s)
    p = next((x for x in s["parts"] if x["id"] == pid), None)
    ensure(
        p
        and set(manifest) == {"id", "instrument", "actions"}
        and manifest["instrument"] == p["instrument"],
        "wrong patch",
    )
    mapping = manifest["actions"]
    ensure(
        isinstance(mapping, dict)
        and all(isinstance(v, str) and v for v in mapping.values()),
        "invalid mapping",
    )
    actions = []
    missing = set()
    for e in plan["semantic"]:
        if e["part"] != pid:
            continue
        for technique in set(filter(None, [e["technique"], e["gesture"], e["bol"]])):
            if technique not in mapping:
                missing.add(technique)
            else:
                actions.append([e["tick"], e["note"], e["action"], mapping[technique]])
    ensure(fingerprint(s) == before, "score mutation")
    return {
        "score": before,
        "patch": manifest["id"],
        "actions": sorted(actions),
        "report": report(unsupported=sorted(missing)),
    }
