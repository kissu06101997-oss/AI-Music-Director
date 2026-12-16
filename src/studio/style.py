"""Abstract local observations and a transposition-invariant retrieval screen."""

import itertools
import re
from collections import defaultdict
from fractions import Fraction as F
from statistics import mean

from .director import MOODS, fields, integer
from .score import ensure, fingerprint, ratio


def windows(notes):
    for i in range(len(notes) - 7):
        segment = notes[i : i + 8]
        intervals = [y[0] - x[0] for x, y in itertools.pairwise(segment)]
        rhythm = [ratio(F(x[1]) / F(segment[0][1])) for x in segment]
        yield i, fingerprint(intervals), fingerprint(rhythm)


def observe(source):
    fields(
        source,
        "id subject permission observed pitches ticks velocities bpm instruments",
    )
    ensure(
        source["permission"] in ("owned", "approved-analysis"), "reference permission"
    )
    ensure(
        source["subject"]
        in ("director", "composer", "genre", "tradition", "production"),
        "subject",
    )
    ensure(re.fullmatch("[A-Za-z0-9_-]{1,60}", source["id"]), "source id")
    from datetime import date

    date.fromisoformat(source["observed"])
    pitches = source["pitches"]
    ticks = source["ticks"]
    velocities = source["velocities"]
    ensure(
        all(type(a) is list for a in (pitches, ticks, velocities))
        and 8 <= len(pitches) == len(ticks) == len(velocities) <= 512,
        "reference shape",
    )
    for items, lo, hi in ((ticks, 1, 15360), (pitches, 0, 127), (velocities, 1, 127)):
        for x in items:
            integer(x, lo, hi)
    inst = source["instruments"]
    ensure(
        type(inst) is list
        and 1 <= len(inst) <= 32
        and all(re.fullmatch("[A-Za-z0-9_-]{1,32}", x) for x in inst),
        "instrument tags",
    )
    return {
        **{
            k: source[k]
            for k in ("id", "observed", "subject", "permission", "instruments")
        },
        "digest": fingerprint(source),
        "register": [min(pitches), max(pitches)],
        "meanStep": round(mean(abs(b - a) for a, b in itertools.pairwise(pitches)), 2),
        "meanVelocity": round(mean(velocities), 2),
        "pitchClasses": sorted({x % 12 for x in pitches}),
        "meanTicks": mean(ticks),
        "bpm": integer(source["bpm"], 30, 300),
        "patterns": list(windows(list(zip(pitches, ticks)))),
    }


def research(brief, sources):
    ensure(type(sources) is list and len(sources) <= 8, "source limit")
    refs = [observe(s) for s in sources]
    ensure(len({r["id"] for r in refs}) == len(refs), "duplicate reference")
    western = brief["tradition"] == "western"
    return {
        "schema": "style/1.0",
        "sources": refs,
        "basis": "local annotations" if refs else "brief and original rules",
        "uncertainty": "unreviewed interpretation, single-line statistics cannot infer harmony or authorship",
        "melody": "stepwise"
        if not refs or mean(r["meanStep"] for r in refs) < 3
        else "arcing",
        "rhythm": "flowing"
        if refs and mean(r["meanTicks"] for r in refs) < 650
        else "measured",
        "tempo": brief["bpm"],
        "orchestration": brief["ensemble"],
        "texture": "alternating lead and response",
        "harmony": "functional minor" if western else "tonic and fifth support",
        "tonalLanguage": brief["tradition"],
        "phrasingBars": 4,
        "arrangement": brief["form"],
        "emotionalArc": brief["arc"],
        "dynamicTargets": [MOODS[m] for m in brief["arc"]],
        "velocityBias": max(
            -8, min(8, round(mean(r["meanVelocity"] for r in refs)) - 75)
        )
        if refs
        else 0,
        "production": "stereo depth send, sidechain and dry stems",
    }


def screen(score, style):
    index = defaultdict(list)
    for source in style["sources"]:
        for at, melody, rhythm in source["patterns"]:
            index[melody].append((source["id"], at, rhythm))
    flags: list = []
    for track in score["parts"]:
        voices = defaultdict(list)
        for n in sorted(track["notes"], key=lambda x: F(x["onset"])):
            if n["sounding"] is not None:
                voices[n["voice"]].append(
                    (n["sounding"], n["duration"], n["id"], n["onset"])
                )
        for voice, line in voices.items():
            for i, melody, rhythm in windows(line):
                for source, offset, ref in index[melody]:
                    ensure(len(flags) < 512, "review budget exceeded")
                    flags.append(
                        {
                            "part": track["id"],
                            "voice": voice,
                            "start": line[i][3],
                            "last": line[i + 7][2],
                            "source": source,
                            "referenceNote": offset,
                            "rhythmMatch": rhythm == ref,
                            "intervalDigest": melody,
                        }
                    )
    return {
        "score": fingerprint(score),
        "style": fingerprint(style),
        "matches": flags,
        "references": len(style["sources"]),
        "scope": "supplied melodic lines only",
    }
