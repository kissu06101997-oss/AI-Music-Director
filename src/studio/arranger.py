"""Seeded phrase construction, accompaniment and ensemble instructions."""

import random

from .director import MOODS
from .score import ensure

SYSTEMS = {
    "western": ("A minor", 57, [0, 2, 3, 5, 7, 8, 10], [], [4], "common time"),
    "hindustani": (
        "Bhupali study",
        60,
        [0, 2, 4, 7, 9],
        ["Sa", "Re", "Ga", "Pa", "Dha"],
        [4, 4, 4, 4],
        "Tintal",
    ),
    "carnatic": (
        "Hamsadhwani study",
        60,
        [0, 2, 4, 7, 11],
        ["Sa", "Ri", "Ga", "Pa", "Ni"],
        [4, 2, 2],
        "Adi",
    ),
}
THEKA = [
    "Dha",
    "Dhin",
    "Dhin",
    "Dha",
    "Dha",
    "Dhin",
    "Dhin",
    "Dha",
    "Dha",
    "Tin",
    "Tin",
    "Ta",
    "Ta",
    "Dhin",
    "Dhin",
    "Dha",
]


def theme(brief, plan, style):
    system = brief["tradition"]
    if system == "mixed":
        system = "hindustani"
    name, sa, steps, syllables, groups, cycle = SYSTEMS[system]
    rng = random.Random(brief["seed"])
    arc = style["melody"] == "arcing"
    seed = brief["contour"] or [
        0,
        rng.choice([1, 2]),
        3 if arc else rng.choice([1, 2, 3]),
        rng.choice([-1, 0, 1]),
    ]
    cell = [v * plan["direction"] for v in seed]
    phrases = []
    for i, section in enumerate(plan["sections"]):
        action = section["function"]
        variation = list(cell)
        if action == "contrast":
            variation = [-v for v in reversed(cell)]
        elif action == "develop":
            variation[i % 4] += rng.choice([-1, 1])
        elif action == "return":
            variation[3] -= 1
        phrases.append(
            dict(
                section,
                cell=variation,
                energy=MOODS[section["mood"]] + style["velocityBias"],
            )
        )
    return {
        "system": system,
        "language": name,
        "sa": sa,
        "steps": steps,
        "syllables": syllables,
        "groups": groups,
        "cycle": cycle,
        "motif": cell,
        "phrases": phrases,
    }


def nearest(pitch, low, high, target):
    options = [n for n in range(low, high + 1) if (n - pitch) % 12 == 0]
    ensure(options, "unplayable pitch class")
    return min(options, key=lambda n: abs(n - target))


def voicing(triad, previous):
    options = []
    for i in range(3):
        inv = triad[i:] + [x + 12 for x in triad[:i]]
        for shift in (-12, 0, 12):
            chord = [x + shift for x in inv]
            if min(chord) >= 48 and max(chord) <= 76:
                options.append(chord)
    return min(options, key=lambda ch: sum(abs(a - b) for a, b in zip(ch, previous)))


def arrange(brief, plan, style, theme):
    western = theme["system"] == "western"
    steps = theme["steps"]
    sa = theme["sa"]

    def pitch(degree):
        octave, i = divmod(degree, len(steps))
        return sa + steps[i] + 12 * octave

    bars = []
    previous = [55, 60, 64]
    for i in range(brief["bars"]):
        phrase = theme["phrases"][i // 4]
        j = i % 4
        last = i == brief["bars"] - 1
        contrast = phrase["function"] == "contrast"
        roots = (
            [5, 2, 3, 4]
            if contrast
            else [0, 3, 1, 4]
            if brief["form"] == "classical"
            else [0, 5, 2, 6]
        )
        root = roots[j] if western else 0
        if last:
            root = 0
        elif western and i == brief["bars"] - 2:
            root = 4
        harmony = (
            [pitch(root + k) for k in (0, 2, 4)] if western else [sa, sa + 7, sa + 12]
        )
        if root == 4 and western:
            harmony[1] += 1
        previous = voicing(harmony, previous)
        # Four quarter beats in eighth-note units. Final tonic has a deliberate release.
        lengths = (
            [2, 1, 1, 4]
            if j == 0
            else [1, 2, 2, 3]
            if j == 1
            else [3, 1, 2, 2]
            if j == 2
            else [4, 2, 2]
        )
        if style["rhythm"] == "flowing" and j == 2:
            lengths = [1, 1, 1, 2, 1, 2]
        if contrast:
            lengths.reverse()
        offset = [0, 1, 2, 0][j] if western else [0, 2, 1, 0][j]
        degrees = [offset + phrase["cell"][t % 4] for t in range(len(lengths))]
        if western:
            degrees[0] = root if root <= 4 else root - 7
        else:
            # Cadential contours are specified in degrees, including the upper Sa.
            degrees = [max(-1, min(5, k)) for k in degrees]
            if j == 2:
                degrees[-3:] = [3, 4, 5] if theme["system"] == "carnatic" else [2, 3, 4]
            if j == 3:
                degrees[-3:] = [2, 1, 0]
        if last:
            degrees, lengths = [0], [7]
        lead = [pitch(d) for d in degrees]
        opposite = pitch((root + 2) if western else (3 if j % 2 == 0 else 0))
        bars.append(
            {
                "bar": i + 1,
                "lead": lead,
                "lengths": lengths,
                "root": pitch(root),
                "chord": previous,
                "response": [
                    opposite,
                    harmony[0] if lead[-1] >= lead[0] else harmony[-1],
                ],
                "energy": phrase["energy"] + [0, 4, 9, -4][j],
                "function": phrase["function"],
                "texture": plan["texture"],
                "cadence": last,
                "accent": (i * 4) % sum(theme["groups"]) == 0,
            }
        )
    return bars


def conduct(arrangement, brief):
    rng = random.Random(brief["seed"] + 713)
    return [
        {
            "index": b["bar"],
            "delay": rng.randrange(1, 5),
            "bpm": brief["bpm"],
            "energy": b["energy"],
            "strong": b["accent"],
        }
        for b in arrangement
    ]
