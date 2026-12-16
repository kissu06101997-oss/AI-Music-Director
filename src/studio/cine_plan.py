"""Host-editable dramatic briefs and seeded competing plans. No model dependency."""

import random
import re

from .director import fields, integer
from .score import ensure, fingerprint
from .style import observe

# Genre constraints and instrumentation priorities, independent of section/phrase writing.
PROFILES = {
    "entrance": (
        "hero elevation telugu entrance mass",
        144,
        48,
        14,
        "Dappu Dappu BigDrum Kick Snare Trumpet Trombone Horn Sub Lead Cello Violin Pad Rise",
    ),
    "menace": (
        "menace villain antagonist",
        88,
        24,
        8,
        "Tuba LowPulse Gong Bass Cello Horn Impact Chenda",
    ),
    "dance": (
        "dance commercial south",
        128,
        48,
        12,
        "Thavil Dholak Kick Snare Sub Lead Pluck Trumpet Shaker Bass Pad CymbalFX",
    ),
    "lyrical": (
        "emotional sorrow tender sadness",
        80,
        32,
        7,
        "Oboe Harp Cello Viola Violin Upright Flute",
    ),
    "pursuit": (
        "action chase fight",
        140,
        48,
        12,
        "BigDrum Timpani Snare Kick Bass Sub Trumpet Horn Violin Cello Pulse Rise",
    ),
    "devotion": (
        "devotional prayer spiritual",
        88,
        28,
        7,
        "Veena Drone Mridangam Ghatam Flute Bells Pad",
    ),
    "romance": (
        "romantic love intimate",
        84,
        24,
        6,
        "Flute Upright Cello Harp Violin Bass",
    ),
    "suspense": (
        "suspense horror fear",
        72,
        20,
        6,
        "Atmos Drone LowPulse Gong Swell Cello",
    ),
    "epic": (
        "epic symphonic orchestral",
        104,
        40,
        17,
        "Horn Trumpet Trombone Tuba Violin Violin Viola Cello Bass Flute Clarinet Bassoon Oboe Harp Timpani BigDrum Crash",
    ),
    "fusion": (
        "folk festival fusion",
        112,
        36,
        10,
        "Parai Dhol Sub Kick Lead Pad Veena Shaker Pulse Flute",
    ),
    "hindustani": ("hindustani bhupali", 84, 28, 5, "Veena Tabla Drone Flute Harp"),
    "carnatic": (
        "carnatic hamsadhwani",
        96,
        32,
        6,
        "Veena Mridangam Ghatam Kanjira Drone Violin",
    ),
    "pop": (
        "pop western song",
        108,
        44,
        9,
        "Lead Pluck Kick Snare Shaker SynthBass Upright Pad Cello",
    ),
    "club": (
        "edm electronic club",
        128,
        48,
        10,
        "Kick Sub Snare Shaker Lead Pad Arp Rise Drop Crash",
    ),
    "panorama": (
        "large panorama mixed",
        96,
        48,
        32,
        "Dappu Chenda Tabla Mridangam Veena Drone BigDrum Timpani Snare Crash Horn Trombone Tuba Trumpet Horn Violin Violin Viola Cello Bass Harp Clarinet Flute Oboe Bassoon Upright Pad Kick Sub Pulse Impact Rise",
    ),
}
# Generated tonal contour is separate from instrument assignment.
SCALES = {
    "minor": [0, 2, 3, 5, 7, 8, 10],
    "major": [0, 2, 4, 5, 7, 9, 11],
    "bhupali": [0, 2, 4, 7, 9],
    "hamsadhwani": [0, 2, 4, 7, 11],
}
BASIS = {
    "contrast": "narrative placement and withheld entrances",
    "rhythm": "independent melody and rhythmic stress",
    "voices": "countermotion and changing instrumental identity",
    "color": "timbre development under a recurring motif",
}


def brief(request):
    fields(
        request,
        "schema text seed",
        "style bpm bars instruments scale energy descriptors",
    )
    ensure(request["schema"] == "cinema/1.0", "request version")
    text = request["text"]
    ensure(type(text) is str and 1 <= len(text.strip()) <= 2048, "brief length")
    words = set(re.findall("[a-z]+", text.lower()))
    ensure(
        not words.intersection(
            {"copy", "imitate", "replicate", "clone", "impersonate"}
        ),
        "original works only",
    )
    scores = {k: len(words.intersection(v[0].split())) for k, v in PROFILES.items()}
    kind = request.get("style", max(scores, key=scores.__getitem__))
    ensure(
        kind in PROFILES and (scores[kind] or "style" in request),
        "select supported intent",
    )
    _, tempo, bars, _, palette = PROFILES[kind]
    explicit = re.search(r"\b(\d{2,3})\s*bpm\b", text.lower())
    tempo = integer(
        request.get("bpm", int(explicit[1]) if explicit else tempo), 60, 160
    )
    bars = integer(request.get("bars", bars), 8, 64)
    ensure(bars % 4 == 0, "complete four-bar units")
    scale = request.get(
        "scale",
        {
            "hindustani": "bhupali",
            "devotion": "bhupali",
            "carnatic": "hamsadhwani",
            "romance": "major",
            "pop": "major",
        }.get(kind, "minor"),
    )
    ensure(scale in SCALES, "unknown scale")
    seats = request.get("instruments", palette.split())
    ensure(
        type(seats) is list
        and 1 <= len(seats) <= 32
        and all(type(s) is str and re.fullmatch("[A-Za-z]{2,24}", s) for s in seats),
        "instrument list",
    )
    energy = integer(
        request.get(
            "energy",
            90
            if words & {"powerful", "urgent", "explosive"}
            else 52
            if words & {"gentle", "quiet", "soft"}
            else 74,
        ),
        30,
        100,
    )
    descriptors = request.get("descriptors", ["contrast", "rhythm", "voices", "color"])
    ensure(
        type(descriptors) is list
        and 1 <= len(descriptors) <= 4
        and set(descriptors) <= BASIS.keys(),
        "unknown descriptor",
    )
    return {
        "schema": "cinematicBrief/1.0",
        "source": fingerprint(text),
        "seed": integer(request["seed"], 0, 2**31 - 1),
        "genre": kind,
        "scale": scale,
        "ensemble": seats,
        "bars": bars,
        "bpm": tempo,
        "energy": energy,
        "descriptors": descriptors,
        "pause": kind in ("entrance", "suspense", "dance")
        or bool(words & {"pause", "silence"}),
        "review": "confirm inferred constraints, language, cultural context and instrumentation",
    }


def alternatives(b, sources=()):
    ensure(len(sources) <= 8, "reference budget")
    observations = [observe(x) for x in sources]
    ensure(
        len({x["id"] for x in observations}) == len(observations), "duplicate source"
    )
    k = b["genre"]
    atmospheric = k in ("lyrical", "romance", "suspense", "devotion")
    intensity = b["energy"]
    if observations:
        intensity += round(
            sum(x["meanVelocity"] - 75 for x in observations) / len(observations) / 3
        )
    base = {
        "schema": "cinematicStyle/1.0",
        "sources": observations,
        "evidence": {v: BASIS[v] for v in b["descriptors"]},
        "basis": "CINEMATIC_ORCHESTRATION_RESEARCH.md and original brief",
        "uncertainty": "proposed arrangement, no idiom or originality endorsement",
        "orchestration": b["ensemble"],
        "genre": k,
        "scale": b["scale"],
        "tempo": b["bpm"],
        "region": "Telugu study" if k == "entrance" else "unverified practice",
        "production": "layered stereo, separate low anchor and transitions",
    }
    out = []
    for variant in range(2):
        rng = random.Random(b["seed"] + variant * 103)
        steps = SCALES[b["scale"]]
        leaps = 3 if atmospheric else 4
        if observations and observations[0]["meanStep"] >= 4:
            leaps += 1
        motif = [
            0,
            rng.choice([0, 1, 2]),
            leaps,
            rng.choice([1, 2, 3]),
            rng.choice([0, 1, 3]),
        ]
        if variant:
            motif = [-a for a in motif]
        modal = len(steps) == 5
        chords = (
            [0] * 4 if modal else rng.choice([[0, 5, 3, 4], [0, 2, 6, 3], [0, 3, 5, 4]])
        )
        count = b["bars"] // 4
        sections = []
        for i in range(count):
            u = i / count
            role = (
                "close"
                if i == count - 1
                else "expose"
                if u < 0.16
                else "answer"
                if u < 0.34
                else "develop"
                if u < 0.5
                else "build"
                if u < 0.66
                else "climax"
            )
            if k == "club" and i in (2, 3, 7, 8):
                role = "build"
            if k == "club" and i in (4, 9):
                role = "climax"
            if k == "club" and i == 6:
                role = "break"
            if k == "pop":
                role = [
                    "verse",
                    "verse",
                    "pre",
                    "chorus",
                    "chorus",
                    "verse",
                    "pre",
                    "chorus",
                    "break",
                    "chorus",
                    "close",
                ][min(10, i * 11 // count)]
            cell = list(motif)
            if role in ("answer", "verse"):
                cell = cell[2:] + cell[:2]
            if role in ("develop", "pre"):
                cell = [-a for a in reversed(cell)]
            if role == "build":
                cell = cell[:2] * 2 + [cell[2]]
            if role == "close":
                cell[-1] = 0
            power = {
                "expose": -20,
                "build": 5,
                "climax": 21,
                "chorus": 19,
                "close": 4,
                "break": -30,
                "pre": 7,
            }.get(role, 0)
            sections.append(
                {
                    "first": 1 + i * 4,
                    "function": role,
                    "motif": cell,
                    "velocity": min(
                        112, max(38, intensity + power + rng.randrange(-4, 5))
                    ),
                    "offset": 2 if k == "epic" and 0.5 <= u < 0.8 else 0,
                }
            )
        gaps = []
        if b["pause"]:
            gaps = [(b["bars"] * 2 // 3) * 4 - 1]
            if k == "dance":
                gaps.append((b["bars"] // 3) * 4 - 1)
        accent = [0, 3, 6, 10, 12] if not variant else [0, 2, 5, 9, 14]
        if "rhythm" not in b["descriptors"]:
            accent = [0, 4, 8, 12 - variant]
        style = dict(
            base,
            melody=motif,
            rhythm=accent,
            harmony=chords,
            arc=[s["function"] for s in sections],
            texture="open" if variant else "interlocking",
            dynamics=[s["velocity"] for s in sections],
        )
        out.append(
            {
                "schema": "arrangementPlan/1.0",
                "style": style,
                "sections": sections,
                "silences": gaps,
                "variant": variant,
                "seed": b["seed"],
                "bars": b["bars"],
                "difference": "inverted, displaced accents and sparser backing"
                if variant
                else "ascending with rhythmic answer",
            }
        )
    return out
