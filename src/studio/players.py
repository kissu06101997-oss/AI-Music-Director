"""Trusted player registry. A strategy emits Score IR, never arbitrary plugin commands."""

from fractions import Fraction as F

from .arranger import THEKA, nearest
from .ensemble import point
from .performance import compile_score
from .render import PROFILES, compile_part, profile
from .score import blank, ensure, fingerprint, note, part, ratio, validate

PLAYERS: dict = {}


def register(name, voices, limits, play):
    ensure(
        name in PROFILES
        and name not in PLAYERS
        and callable(play)
        and 1 <= voices <= 15,
        "invalid player",
    )
    PLAYERS[name] = (voices, limits, play)


def capabilities(names):
    out = {}
    for name in names:
        ensure(name in PLAYERS, "unregistered player")
        cap, limits, _ = PLAYERS[name]
        patch = profile(name)
        out[name] = {
            "range": [patch["low"], patch["high"]],
            "polyphony": min(cap, patch["voices"]),
            "techniques": sorted(patch["actions"]),
            "controls": PROFILES[name][-1],
            "limitations": limits,
            "patch": fingerprint(patch),
            "tuning": "A440",
            "bendCents": patch["bend"],
        }
    return out


def keys(b, put):
    for i, n in enumerate(b["chord"]):
        at = 0 if b["cadence"] else [0, 1, 3][i]
        put(
            at,
            3 if b["cadence"] else 2 if i == 0 else 1,
            n,
            -6 + i * 3,
            voice=str(i + 1),
            pedal=True,
        )
    if not b["cadence"] and b["texture"] == "layered":
        put(2, 1, b["chord"][0] + 12, -9, voice="1")


def violin(b, put):
    t = F(0)
    for i, (k, d) in enumerate(zip(b["lead"], b["lengths"])):
        length = F(d, 2)
        put(
            t,
            length,
            nearest(k, 55, 71, 65),
            -5 if i else 0,
            "tenuto" if length >= 1 else "normal",
            vibrato=length >= 2,
        )
        t += length


def cello(b, put):
    for i, k in enumerate(b["response"]):
        if b["cadence"] and i:
            break
        put(
            2 * i,
            3 if b["cadence"] else 2,
            nearest(b["root"] if b["cadence"] else k, 44, 63, 53),
            4,
            "tenuto",
        )


def bass(b, put):
    put(0, 2, nearest(b["root"], 28, 44, 36), -4)
    if not b["cadence"]:
        put(2, 1, nearest(b["root"] + 7, 28, 44, 39), -13, "staccato")


def mallet(b, put):
    for i, t in enumerate([0] if b["cadence"] else [F(3, 2), F(7, 2)]):
        put(t, F(1, 2), nearest(b["lead"][i], 67, 83, 75), -19)


def pad(b, put):
    put(0, 3 if b["cadence"] else 4, b["root"] - 12, -31, sweep=True)


def tabla(b, put):
    for j in range(1 if b["cadence"] else 4):
        index = ((b["bar"] - 1) * 4 + j) % 16
        bol = THEKA[index]
        put(
            j,
            F(3, 4),
            60,
            6 if index == 0 else -16 if 8 <= index < 12 else -7,
            "stroke",
            bol=bol,
        )
        if b["function"] == "contrast" and j == 3:
            put(F(15, 4), F(1, 4), 60, -22, "stroke", bol="Na")


def veena(b, put):
    t = F(0)
    for i, (k, d) in enumerate(zip(b["lead"], b["lengths"])):
        put(t, F(d, 2), k, 3 if i == 0 else -3, ornament=(d >= 2 and not b["cadence"]))
        t += F(d, 2)


register("Piano", 4, "single-hand span ≤12, binary sustain", keys)
register(
    "Violin",
    1,
    "sample vibrato, sustained gate only, no recorded legato transitions",
    violin,
)
register("Cello", 1, "section bow proxy, tuning screen pending", cello)
register("Bass", 1, "pizzicato only, tuning screen pending", bass)
register("Percussion", 1, "marimba, fixed mallet", mallet)
register("Synth", 1, "single filtered drone line", pad)
register("Tabla", 1, "fixed bol vocabulary, no measured finger force", tabla)
register("Veena", 1, "two-semitone gesture bound, fixed pluck", veena)


def check_line(track, cap):
    active: list = []
    last = None
    for n in sorted(track["notes"], key=lambda n: F(n["onset"])):
        t = F(n["onset"])
        end = t + F(n["duration"])
        active = [pair for pair in active if pair[0] > t]
        active.append((end, n["sounding"]))
        ensure(len(active) <= cap["polyphony"], "player capacity")
        pitches = [k for _, k in active]
        ensure(max(pitches) - min(pitches) <= 12, "hand span")
        ensure(cap["range"][0] <= n["sounding"] <= cap["range"][1], "register")
        ensure(n["technique"] in cap["techniques"], "unmapped articulation")
        if last is not None and track["instrument"] == "Tabla":
            ensure(t - last >= F(1, 6), "stroke spacing")
        if track["instrument"] in ("Cello", "Violin"):
            ensure(end - t <= 4, "bow budget")
        last = t
    ensure(active, "empty performance")


def perform(name, theme, arrangement, conductor, capabilities):
    player = PLAYERS[name][2]
    system = theme["system"]
    pid = "tabla" if name == "Tabla" else system if name == "Veena" else "western"
    track = part(name, pid)
    if name in ("Bass", "Cello"):
        track["clef"] = "F"
    scale = dict(zip(theme["steps"], theme["syllables"]))
    for b, c in zip(arrangement, conductor, strict=True):
        bar = b["bar"]
        ensure(c["index"] == bar, "conductor mismatch")
        if len(arrangement) > 8 and not b["cadence"]:
            if name in ("Percussion", "Bass") and bar <= 4:
                continue
            if name == "Violin" and "Veena" in capabilities and (bar - 1) // 4 % 2 == 0:
                continue
            if name == "Veena" and "Violin" in capabilities and (bar - 1) // 4 % 2:
                continue
            if b["texture"] == "space" and name == "Synth" and bar % 4 == 2:
                continue

        def put(
            at,
            duration,
            pitch,
            delta,
            action="normal",
            *,
            voice="1",
            pedal=False,
            vibrato=False,
            bol="",
            sweep=False,
            ornament=False,
            c=c,
            bar=bar,
        ):
            # Keep downbeats and cyclic strokes fixed. Shorten late notes at the right edge.
            lag = F(c["delay"], 240) if at and not bol else F(0)
            dur = F(duration) - lag
            velocity = max(
                24, min(114, c["energy"] + delta + (5 if not at and c["strong"] else 0))
            )
            gate = dur / 2 if action == "staccato" else dur
            points = [
                point("cc11", 0, 95),
                point("cc11", gate / 2, 118),
                point("cc11", gate, 82),
            ]
            if pedal:
                points.extend([point("cc64", 0, 127), point("cc64", dur, 0)])
            if sweep or bol in ("Dha", "Dhin"):
                points.extend(
                    [
                        point("cc1", 0, 12),
                        point("cc1", gate / 2, 78),
                        point("cc1", gate, 7),
                    ]
                )
            gesture = swara = ""
            if name == "Veena" and system != "western":
                degree = (pitch - theme["sa"]) % 12
                ensure(degree in scale, "raga pitch")
                swara = scale[degree]
                if ornament:
                    gesture = action = "meend" if system == "hindustani" else "gamaka"
                    values = (
                        [-5100, -2350, -450, 0]
                        if action == "meend"
                        else [0, 3500, -500, 2750, 0]
                    )
                    points.extend(
                        point("bend", gate * i / (len(values) - 1), v)
                        for i, v in enumerate(values)
                    )
            if vibrato:
                points.extend(
                    point("bend", gate * i / 12, v)
                    for i, v in enumerate([0, 300, 0, -300] * 3 + [0])
                )
            track["notes"].append(
                note(
                    name + str(len(track["notes"])),
                    4 * (bar - 1) + at + lag,
                    dur,
                    pitch,
                    bar,
                    technique=action,
                    phrase="P" + str(1 + (bar - 1) // 4),
                    voice=voice,
                    velocity=velocity,
                    dynamic="p" if velocity < 62 else "mf" if velocity < 89 else "f",
                    swara=swara,
                    gesture=gesture,
                    bol=bol,
                    points=points,
                )
            )

        player(b, put)
    check_line(track, capabilities[name])
    return track


def assemble(brief, theme, tracks):
    s = blank()
    s.update(
        bars=brief["bars"],
        sa=theme["sa"],
        drone=theme["sa"] - 12,
        title=theme["language"] + " " + brief["purpose"],
        tempo=[{"beat": "0/1", "bpm": ratio(brief["bpm"])}],
        tala={"name": theme["cycle"], "cycle": sum(theme["groups"])},
        parts=list(tracks),
    )
    validate(s)
    compile_score(s)
    for t in s["parts"]:
        compile_part(s, t, 48000, profile(t["instrument"]), "0" * 64)
    return s


def phrase_budget(track, tempo, kind, maximum_seconds, recovery_ms):
    """Check a monophonic breath or bow plan. Limits must come from a reviewed part."""
    from .director import integer
    from .timing import musical

    ensure(kind in ("breath", "bow"), "unsupported budget")
    limit = integer(maximum_seconds, 1, 60) * 48000
    reset = integer(recovery_ms, 1, 3000) * 48
    start = last = None
    spans = []
    for n in sorted(track["notes"], key=lambda x: F(x["onset"])):
        if n["sounding"] is None:
            continue
        at = musical(F(n["onset"]), tempo, 48000)
        stop = musical(F(n["onset"]) + F(n["duration"]), tempo, 48000)
        ensure(last is None or last <= at, "requires monophonic assignment")
        if (
            last is None
            or at - last >= reset
            or (kind == "bow" and n["technique"] != "legato" and not n["tie"])
        ):
            start = at
            spans.append({"start": at, "notes": []})
        ensure(start is not None and stop - start <= limit, "budget exceeded: " + kind)
        spans[-1]["end"] = stop
        spans[-1]["notes"].append(n["id"])
        last = stop
    ensure(spans, "empty phrase")
    return {
        "kind": kind,
        "rate": 48000,
        "limit": limit,
        "recovery": reset,
        "groups": spans,
        "render": "symbolic feasibility only",
    }
