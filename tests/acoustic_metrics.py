"""Optional offline analysis only. System Python with NumPy and FFmpeg."""

import hashlib
import json
import subprocess
from pathlib import Path

import numpy as np

ROOT = Path("renders/Qualification")
RATE = 48000


def hash_file(p):
    with p.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def db(x):
    return round(float(20 * np.log10(max(1e-10, x))), 4)


def level(a):
    return db(np.sqrt(np.mean(a * a)))


def audio(p):
    b = subprocess.check_output(
        [
            "ffmpeg",
            "-v",
            "error",
            "-i",
            str(p),
            "-ar",
            "48000",
            "-ac",
            "1",
            "-f",
            "f32le",
            "pipe:1",
        ]
    )
    x = np.frombuffer(b, "<f4").astype(float)
    assert np.isfinite(x).all() and np.max(abs(x)) < 1
    return x


def spectra(x, expected=None):
    m = 2**17
    amp = abs(np.fft.rfft(x * np.hanning(len(x)), n=m))
    freq = np.fft.rfftfreq(m, 1 / RATE)
    peak = int(amp.argmax())
    result = {
        "dominantHz": round(float(freq[peak]), 2),
        "centroidHz": round(float(np.dot(freq, amp) / amp.sum()), 2),
        "above2kEnergyPct": round(
            float(np.sum(amp[freq >= 2000] ** 2) / np.sum(amp**2) * 100), 4
        ),
    }
    if expected:
        center = int(
            np.argmax(amp * ((freq > expected * 0.89) & (freq < expected * 1.12)))
        )
        l, c, r = np.log(amp[center - 1 : center + 2] + 1e-14)
        fundamental = (center + 0.5 * (l - r) / (l - 2 * c + r)) * RATE / m
        result.update(
            targetHz=round(expected, 3),
            candidateHz=round(float(fundamental), 3),
            cents=round(float(1200 * np.log2(fundamental / expected)), 2),
            relativePartialDB=[
                db(amp[abs(freq - i * fundamental) < 4].max() / amp.max())
                for i in range(1, 7)
            ],
        )
    return result


def transient(x):
    x = x[: min(len(x) // 48 * 48, 24000)]
    e = np.sqrt(np.mean(x.reshape(-1, 48) ** 2, axis=1))
    return {
        "first10PercentMs": int(np.argmax(e >= 0.1 * max(e))),
        "peakMs": int(e.argmax()),
        "earlyVsLateDB": level(x[:4800]) - level(x[-4800:]),
        **spectra(x),
    }


def measure(p):
    a = audio(p)
    score = json.loads(p.with_suffix(".json").read_bytes())["score"]
    midi = score["parts"][0]["notes"][1]["sounding"]
    x = a[2 * RATE : 4 * RATE]
    e = np.sqrt(np.mean(x.reshape(-1, 48) ** 2, axis=1))
    levels = [level(a[t * RATE : int((t + 1.5) * RATE)]) for t in (0, 2, 4)]
    record = {
        "peakDB": db(abs(a).max()),
        "levelsDB": levels,
        "dynamicDB": levels[-1] - levels[0],
        "attack": transient(x),
        "decayDB": level(x[12000:24000]) - level(x[48000:60000]),
        "lastAboveMinus80MsRelativeOff": int(np.flatnonzero(e > 1e-4)[-1]) - 1500,
        "pitch": spectra(x[24000:48000], 440 * 2 ** ((midi - 69) / 12)),
        "tailDB": level(a[-RATE:]),
        "techniqueDeltaDB": level(a[8 * RATE : 10 * RATE] - x),
        "overlapDB": level(a[13 * RATE : 13 * RATE + 12000]),
        "transitionDB": level(a[14 * RATE : 18 * RATE]),
        "bendPeakHz": [
            spectra(a[8 * RATE + i : 8 * RATE + i + 4800])["dominantHz"]
            for i in [0, 9600, 21600, 33600, 48000]
        ],
    }
    return record


def main():
    rows = {}
    for p in sorted((ROOT / "Before").glob("*.wav")):
        name = p.stem
        row = rows[name] = {}
        for version in ("Before", "After"):
            path = ROOT / ("Final" if version == "After" else version) / p.name
            qc = json.loads(path.with_suffix(".qc.json").read_text())
            row[version] = measure(path)
            row[version]["pcm"] = qc["main"]["pcm"]
            if version == "After":
                assert (
                    qc["repeat"]["pcm"]
                    == qc["main"]["pcm"]
                    != qc["noExpression"]["pcm"]
                )
                row["expressionOff"] = qc["noExpression"]["pcm"]
        row["changed"] = row["Before"]["pcm"] != row["After"]["pcm"]
    refs = {}
    for name, file, target in [("Tabla", "dha.mp3", 18), ("Veena", "veena.mp3", 8)]:
        path = Path(".local") / file
        a = audio(path)
        start = 0
        if name == "Veena":
            # Largest positive frame energy rise with half a second available.
            e = np.mean(a[: len(a) // 480 * 480].reshape(-1, 480) ** 2, axis=1)
            start = int(np.argmax(np.diff(e[:-51]))) * 480
        refs[name] = {
            "file": hash_file(path),
            "referenceStart": start,
            "reference": transient(a[start : start + 24000]),
        }
        for version in ("Before", "After"):
            a = audio(
                ROOT / ("Final" if version == "After" else version) / (name + ".wav")
            )
            refs[name][version] = transient(a[target * RATE : target * RATE + 24000])
    hits = audio(ROOT / "Final/TablaVocabulary.wav")
    bols = {
        k: transient(hits[672000 + i * 12000 : 684000 + i * 12000])
        for i, k in enumerate(
            ["Dha", "Dhin", "Na", "Tin", "Tun", "Ta", "Te", "Ge", "Ke"]
        )
    }
    report = {
        "analysis": "central 500 ms target-band peak, tuning screening only. 1 ms RMS. Negative end means natural decay before gate. Energy floor -200 dB.",
        "numpy": np.__version__,
        "instruments": rows,
        "comparison": refs,
        "bolWindows": bols,
    }
    Path("docs/validation/PHASE_5_ACOUSTIC_MEASUREMENTS.json").write_text(
        json.dumps(report, indent=2, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    main()
