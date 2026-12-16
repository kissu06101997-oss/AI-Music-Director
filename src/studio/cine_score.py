"""Deterministic section writing, independent seat parts and control-safe projections."""

import random
from fractions import Fraction as F

from .arranger import THEKA, nearest
from .cine_data import compile_line, contact, roster, seat
from .cine_plan import SCALES
from .ensemble import point
from .performance import compile_score
from .score import blank, ensure, note, part, ratio, validate


def allocate(plan, caps):
    rows = []
    leads = 0
    for i, name in enumerate(plan["style"]["orchestration"]):
        ensure(name in caps, "missing player " + name)
        c = caps[name]
        role = c["role"]
        if role == "hook":
            role = ["hook", "response", "counter", "color"][leads % 4]
            leads += 1
        rows.append(seat(f"S{i + 1:02}", name, role, c))
    return roster(rows, caps)


def groove(group, steps, swung=False):
    # Equal subdivisions of an exact beat span. Even grids may use a 2:1 swing.
    ensure(0 < group <= 16 and 1 <= steps <= 64, "grid bounds")
    return [
        F(i * group, steps) + (F(group, steps * 3) if swung and i % 2 else 0)
        for i in range(steps)
    ]


def timeline(plan):
    s = blank()
    v = plan["style"]
    k = v["genre"]
    tempo = v["tempo"]
    s.update(
        title="Studio " + k,
        bars=plan["bars"],
        tempo=[{"beat": "0/1", "bpm": ratio(tempo)}],
    )
    if k == "pursuit":
        for ix, delta in [(1, -8), (2, 8)]:
            s["tempo"].append(
                {"beat": ratio(4 * (s["bars"] * ix // 3)), "bpm": ratio(tempo + delta)}
            )
    if v["scale"] in ("bhupali", "hamsadhwani"):
        s["tala"] = (
            {"name": "Tintal", "cycle": 16}
            if v["scale"] == "bhupali"
            else {"name": "Adi", "cycle": 8}
        )
    return s


def write_line(plan, row, cap):
    style = plan["style"]
    name = row["instrument"]
    idx = int(row["seat"][1:]) - 1
    role = row["role"]
    genre = style["genre"]
    sequence = style["orchestration"]
    twin = sequence[:idx].count(name)
    system = style["scale"]
    scale = SCALES[system]
    modal = len(scale) == 5
    profile = (
        "tabla"
        if name == "Tabla"
        else ("hindustani" if system == "bhupali" else "carnatic")
        if name == "Veena" and modal
        else "western"
    )
    line = part(row["seat"], profile)
    line.update(name=name + " " + row["seat"], instrument=name)
    if cap["range"][1] < 59:
        line["clef"] = "F"
    events: list = []
    total = plan["bars"]
    options = cap["techniques"]
    for i in range(total):
        sec = plan["sections"][i // 4]
        fn = sec["function"]
        bar = i + 1
        last = bar == total
        hot = fn in ("climax", "chorus")
        build = fn in ("build", "pre")
        spare = fn in ("expose", "break", "verse")
        # Keep each player's sequence stable under edits to other seats.
        rng = random.Random(plan["seed"] * 200000 + 100 * i + idx)
        if total >= 16 and not last:
            if fn == "break" and role not in ("hook", "bed", "cycle", "anchor"):
                continue
            if (
                i < 4
                and len(sequence) >= 8
                and idx >= 4
                and role not in ("bed", "hook")
            ):
                continue
            if genre == "fusion" and i < 8 and cap["family"] in ("electronic", "fx"):
                continue
            if (
                genre == "entrance"
                and i < 8
                and name
                in ("Trumpet", "Trombone", "Horn", "Snare", "Lead", "Kick", "BigDrum")
            ):
                continue
            if role in ("counter", "color") and spare and i % 2:
                continue
            if (
                plan["variant"]
                and not hot
                and i % 4 == 1
                and role in ("pulse", "color", "bed")
            ):
                continue
        root = style["harmony"][(i // 2 if fn == "verse" else i) % 4]
        if last:
            root = 0
        base = 60 + sec["offset"]
        cell = sec["motif"]

        def pitch(d, base=base):
            octv, j = divmod(d, len(scale))
            return base + scale[j] + 12 * octv

        velocity = sec["velocity"] + (i % 4) * 4 - 6
        cut = next((x - 4 * i for x in plan["silences"] if 4 * i <= x < 4 * i + 4), 4)
        if genre == "suspense" and cut < 4:
            cut = 2
        if genre == "menace" and i % 8 == 7:
            cut = 2
        notes: list = []

        def add(at, dur, deg, weight=0, act=None, notes=notes):
            notes.append((F(at), F(dur), deg, weight, act))

        accents = style["rhythm"]
        if (
            genre == "entrance"
            and 24 <= i < 28
            and name in ("Snare", "Lead", "Violin", "Kick")
        ):
            continue
        if genre == "entrance" and 28 <= i < 31 and role == "cycle":
            accents = list(range(15))
        if role == "cycle":
            if name == "Tabla":
                for j in range(4):
                    add(
                        j,
                        F(3, 4),
                        0,
                        9 if (i * 4 + j) % 16 == 0 else -7,
                        THEKA[(4 * i + j) % 16],
                    )
            else:
                pattern = [0, 4, 6, 8, 12, 14] if modal else accents + [15]
                cross = genre == "panorama" and name == "Chenda"
                if cross:
                    for j, t in enumerate(groove(4, 6)):
                        add(t, F(1, 3), 0, 6 if j % 3 == 0 else -15)
                    pattern = []
                if twin:
                    pattern = [2, 5, 8, 11, 14] if i % 2 == 0 else [1, 4, 7, 9, 13, 15]
                if build and i % 4 >= 2 or hot and i % 4 == 3:
                    pattern = sorted(set(pattern + [1, 5, 7, 9, 11, 13, 14]))
                if i % 4 == 3 and not modal:
                    pattern = sorted(set(pattern + [13, 14, 15]))
                for j in [] if cross else sorted(set(pattern)):
                    action = options[
                        0
                        if j in (0, 6, 12)
                        else 1 + ((j + i + twin) % (len(options) - 1))
                    ]
                    add(
                        F(j, 4),
                        F(1, 4),
                        0,
                        9 if j in (0, 6, 12) else -15 + rng.randrange(10),
                        action,
                    )
        elif role == "pulse":
            pattern = {
                "Kick": [0, 4, 8, 12]
                if genre in ("club", "dance")
                else [0, 6, 10]
                if i % 2 == 0
                else [0, 4, 12],
                "BigDrum": [0, 10] if hot else [0] if i % 2 == 0 else [12],
                "Snare": [4, 12],
                "Claves": [3, 7, 10],
                "Timpani": [0, 6, 12] if hot else [0, 10],
            }.get(name, [2, 6, 10, 14])
            if name == "Snare" and (build or bar % 8 == 0):
                pattern += [13, 14, 15]
            if last:
                pattern = [0]
            for j in sorted(set(pattern)):
                add(F(j, 4), F(1, 4), root, 5 if j == 0 else -5)
        elif role == "lift":
            if name in ("Rise", "Swell", "Whoosh"):
                if i % 4 != 3 and not build:
                    continue
                add(0, 4, 0, -19)
            else:
                if i % 4 or i == 0 and total > 8:
                    continue
                add(0, 2, 0, -15)
        elif role == "anchor":
            if name == "Drone":
                add(0, 4, 0, -18)
            elif name in ("Tuba", "Bass", "Upright"):
                add(0, F(7, 4), root, -7)
                if not last:
                    add(2, F(3, 2), root + (0 if modal else 4), -12)
            else:
                for j in (
                    [0, (5 + i % 4), 13]
                    if genre == "suspense"
                    else [0, 6, 10]
                    if i % 2 == 0
                    else [0, 4, 12]
                ):
                    add(F(j, 4), F(3, 4), root, -3)
        elif role == "motor":
            grid = groove(4, 8, genre == "dance" and i % 4 == 2)
            if genre == "pursuit":
                grid = groove(4, 6)
            for j, at in enumerate(grid):
                add(at, F(1, 4), root + [0, 2, 4, 2][(j + i) % 4], -12 if j % 2 else -6)
        elif role == "bed":
            degree = root + (
                [0, 2, 4][(idx + twin) % 3] if not modal else (3 if idx % 2 else 0)
            )
            if name in ("Atmos", "Pad", "Vowel"):
                add(0, 4, degree, -19)
            elif name == "Harp":
                for j in range(4):
                    add(j, F(3, 4), root + [0, 2, 4, 2][j], -9)
            else:
                add(0, F(7, 4), degree, -11)
                add(2, F(7, 4), degree + (1 if cell[-1] < cell[1] else -1), -14)
        else:
            # Alternating leads, displaced replies and contrary motion.
            rhythm = accents
            if genre in (
                "romance",
                "lyrical",
                "devotion",
                "suspense",
                "hindustani",
                "carnatic",
            ):
                rhythm = [0, 6, 10] if i % 2 == 0 else [0, 4, 8, 14]
            if role == "response":
                rhythm = [6, 10, 14] if i % 2 else [8, 12]
            if role == "counter":
                rhythm = [0, 6, 12] if i % 2 else [2, 10]
            if role == "color":
                rhythm = [4, 10]
            if spare and role == "hook" and i % 2:
                rhythm = rhythm[:2]
            if last:
                rhythm = [0]
            degrees = [
                root + cell[j % 5] + (i % 4 if i % 4 < 3 else -1)
                for j in range(len(rhythm))
            ]
            if role == "counter":
                degrees = [root + 2 - cell[j] for j in range(len(rhythm))]
            if role == "response":
                degrees = list(reversed(degrees))
            if modal and i % 4 == 2 and len(degrees) >= 3:
                degrees[-3:] = [3, 4, 5] if system == "hamsadhwani" else [2, 3, 4]
            if modal and i % 4 == 3 and len(degrees) >= 3:
                degrees[-3:] = [2, 1, 0]
            if last:
                degrees = [0]
            for j, t in enumerate(rhythm):
                gap = F((rhythm + [16])[j + 1] - t, 4)
                length = (
                    gap if modal and name == "Veena" else max(F(1, 4), gap - F(1, 4))
                )
                if cap["family"] in ("winds", "brass"):
                    length = min(length, F(7, 4))
                add(F(t, 4), length, degrees[j], 3 if j == 0 else -3)
        for j, (at, dur, d, stress, action) in enumerate(notes):
            dur = min(dur, cut - at)
            if dur <= 0:
                continue
            lo, hi = cap["range"]
            key = (
                lo
                if lo == hi
                else nearest(
                    pitch(d), lo, hi, (lo + hi) // 2 + ((idx + twin) % 3 - 1) * 2
                )
            )
            if action is None:
                action = options[0]
                if "long" in options:
                    if "short" in options and (dur <= F(3, 4) or build):
                        action = "short"
                    elif "tremolo" in options and fn == "develop" and i % 2:
                        action = "tremolo"
                    elif "pluck" in options and spare:
                        action = "pluck"
                    else:
                        action = "long"
            tech = "normal"
            swara = gesture = bol = ""
            points = []
            if name == "Tabla":
                bol = action
                tech = "stroke"
            if profile in ("hindustani", "carnatic"):
                swara = (
                    ["Sa", "Re", "Ga", "Pa", "Dha"]
                    if profile == "hindustani"
                    else ["Sa", "Ri", "Ga", "Pa", "Ni"]
                )[d % 5]
                if dur >= 1 and not last:
                    gesture = tech = action = (
                        "meend" if profile == "hindustani" else "gamaka"
                    )
                    bend = (
                        [-4400, -2600, -700, 0]
                        if action == "meend"
                        else [0, 3100, -500, 2300, 0]
                    )
                    points = [
                        point("bend", dur * m / (len(bend) - 1), x)
                        for m, x in enumerate(bend)
                    ]
            if action == "tremolo":
                tech = "tremolo"
            if action == "short":
                tech = "accent"
            if dur >= 1:
                points.extend(
                    [
                        point("cc11", 0, 98),
                        point("cc11", dur / 2, 120),
                        point("cc11", dur, 86),
                    ]
                )
            vel = min(122, max(27, velocity + stress + rng.randrange(-4, 5)))
            n = note(
                row["seat"] + "N" + str(len(events)),
                4 * i + at,
                dur,
                key,
                bar,
                phrase=f"P{i // 4 + 1}",
                velocity=vel,
                dynamic="p" if vel < 62 else "mf" if vel < 89 else "f",
                technique=tech,
                bol=bol,
                points=points,
                swara=swara,
                gesture=gesture,
            )
            line["notes"].append(n)
            hand = cap["effectors"][j % len(cap["effectors"])]
            pos = (
                170
                if action in ("center", "bass", "Dha", "open")
                else rng.randrange(530, 880)
            )
            events.append(
                contact(
                    n,
                    row,
                    cap,
                    action,
                    hand,
                    pos,
                    0 if not at or bol else rng.randrange(20, 260),
                )
            )
    ensure(events, "empty part " + name)
    return {"line": line, "contacts": events}


def ports(s):
    # One file per destination. No wheel or pedal sharing across ports.
    parts = s["parts"]
    for i in range(0, len(parts), 12):
        yield dict(s, parts=parts[i : i + 12])


def compile_ensemble(s, rows, caps, contacts):
    validate(s)
    roster(rows, caps)
    for port in ports(s):
        compile_score(port)
    return {
        row["seat"]: compile_line(
            s, line, row, caps[row["instrument"]], contacts[row["seat"]]
        )
        for row, line in zip(rows, s["parts"], strict=True)
    }
