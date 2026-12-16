"""Recognition probes use the first eight hook attacks with equalized timbre and rhythm."""

import random
import wave
from pathlib import Path

from studio.cine_dsp import np, perform
from studio.cine_voices import registry
from studio.inventory import sha

from .cinema_lab import OUT, write
from .cinema_package import get


def main():
    rng = random.Random(27063)
    probes = {}
    folder = OUT / "Hooks"
    folder.mkdir(exist_ok=True)
    for name in ("T01", "T03", "T07", "T13"):
        f = OUT / name / "original"
        row = next(r for r in get(f / "Direction.json")["seats"] if r["role"] == "hook")
        ev = get(f / "Applied.json")[row["seat"]][:8]
        pitches = [e["pitch"] + 1 for e in ev]
        assert min(pitches) >= 60 and max(pitches) <= 80
        choices = [pitches]
        while len(choices) < 4:
            p = pitches.copy()
            rng.shuffle(p)
            if (
                p not in choices
                and sum(x != y for x, y in zip(p, pitches, strict=True)) >= 5
            ):
                choices.append(p)
        rng.shuffle(choices)
        files = {}
        for ch, notes in zip("ABCD", choices, strict=True):
            hits = [
                {
                    "note": f"H{i}",
                    "start": 12000 * i,
                    "end": 12000 * i + 10000,
                    "gesture": "fm",
                    "velocity": 86,
                    "pitch": pitch,
                    "points": [],
                    "duration": "1/2",
                }
                for i, pitch in enumerate(notes)
            ]
            data, _ = perform(registry()["Lead"], hits, 120000, [])
            path = folder / (name + "-" + ch + ".wav")
            pcm = np.rint(data * 32767).astype("<i2").tobytes()
            if not path.exists():
                with wave.open(str(path), "wb") as f:
                    f.setparams((1, 2, 48000, 0, "NONE", ""))
                    f.writeframes(pcm)
            with wave.open(str(path)) as f:
                assert f.readframes(120000) == pcm
            files[ch] = sha(path)
        probes[name] = {
            "target": "ABCD"[choices.index(pitches)],
            "notes": [e["note"] for e in ev],
            "hashes": files,
        }
    write(OUT / "PrivateHooks.json", probes)
    write(
        Path("docs/validation/PHASE_6B_HOOKS.json"),
        {
            "method": "First eight lead attacks transposed +1, constant FM voice and durations, three shuffled distractors",
            "hashes": {k: v["hashes"] for k, v in probes.items()},
            "reviews": [],
        },
    )


if __name__ == "__main__":
    main()
