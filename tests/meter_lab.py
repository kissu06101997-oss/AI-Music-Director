"""Original generated subset of EBU Tech 3341:2023 Table 1. No test media distribution."""

import math
import shutil
import subprocess
import tempfile
from array import array
from pathlib import Path

from studio.inventory import sha
from studio.listening import meter
from studio.render import broadcast


def measure():
    records = []
    levels = [
        [(20, -23)],
        [(20, -33)],
        [(10, -36), (60, -23), (10, -36)],
        [(10, -72), (10, -36), (60, -23), (10, -36), (10, -72)],
        [(20, -26), (20.1, -20), (20, -26)],
    ]
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        for i in [1, 2, 3, 4, 5, 15, 16, 17, 18, 19]:
            raw = folder / f"{i}.raw"
            target = folder / f"{i}.wav"
            with raw.open("wb") as f:
                if i <= 5:
                    for duration, db in levels[i - 1]:
                        values = array(
                            "f",
                            (
                                10 ** (db / 20) * math.sin(math.tau * j / 48)
                                for j in range(48)
                                for _ in range(2)
                            ),
                        )
                        f.write(values.tobytes() * round(duration * 1000))
                else:
                    divisor, phase = [(4, 0), (4, 45), (6, 60), (8, 67.5), (4, 45)][
                        i - 15
                    ]
                    n = 48000 * 4
                    amplitude = 1.41 if i == 19 else 0.50
                    values = array("f")
                    for j in range(n):
                        x = (
                            amplitude
                            * math.sin(math.tau * j / divisor + math.radians(phase))
                            * min(1, j / 480, (n - 1 - j) / 480)
                        )
                        values.extend([x, x])
                    values.tofile(f)
            broadcast(raw, target, 48000, "meter")
            r = meter(target)
            expected = -33 if i == 2 else -23 if i <= 5 else 3 if i == 19 else -6
            metrics = (
                ["maxMomentaryLUFS", "maxShortLUFS", "integratedLUFS"]
                if i <= 2
                else ["integratedLUFS"]
                if i <= 5
                else ["truePeakDBTP"]
            )
            lo, hi = (-0.1, 0.1) if i <= 5 else (-0.4, 0.2)
            records.append(
                {
                    "case": i,
                    "pcm": sha(raw),
                    "readback": r,
                    "metrics": metrics,
                    "expected": expected,
                    "limits": [lo, hi],
                    "passed": all(
                        lo <= round(r[k] - expected, 4) <= hi for k in metrics
                    ),
                }
            )
    exe = Path(shutil.which("ffmpeg"))
    return {
        "reference": "EBU Tech 3341 (2023) Table 1, generated 48 kHz stereo subset",
        "cases": records,
        "ffmpeg": sha(exe),
        "version": subprocess.check_output([exe, "-version"], text=True).splitlines()[
            0
        ],
    }


if __name__ == "__main__":
    from .audio_lab import save

    data = measure()
    save("R19_METERS", data)
    for r in data["cases"]:
        print(r["case"], r["passed"], [r["readback"][k] for k in r["metrics"]])
    assert all(x["passed"] for x in data["cases"])
