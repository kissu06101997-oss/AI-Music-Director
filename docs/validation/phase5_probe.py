"""Readiness only. Synthetic timing markers, no studio renderer or audio device."""

import hashlib
import json
import platform
import sys
import tempfile
import wave
from array import array
from fractions import Fraction
from pathlib import Path

from studio.timing import musical, ticks


def require(condition):
    if not condition:
        raise RuntimeError("probe mismatch")


def test(rate):
    tempo = [{"beat": "0/1", "bpm": "120/1"}, {"beat": "3/1", "bpm": "90/1"}]
    beats = [Fraction(0), Fraction(1, 7), Fraction(3), Fraction(13, 4), Fraction(5)]
    positions = [musical(t, tempo, rate) for t in beats]
    oracle = [
        round(rate * (min(t, 3) / Fraction(2) + max(0, t - 3) * Fraction(2, 3)))
        for t in beats
    ]
    require(positions == oracle)
    via_midi = [musical(Fraction(ticks(t), 960), tempo, rate) for t in beats]
    length = positions[-1] + rate // 4
    hashes = []
    with tempfile.TemporaryDirectory() as root:
        for block in (64, 257, 1024):
            stems = []
            for lane, latency in enumerate((0, 137)):
                raw = array("h", [0]) * (length + latency)
                for start in range(0, length, block):
                    for p in positions:
                        if start <= p < start + block:
                            raw[p + latency] = 1000 * (lane + 1)
                pcm = raw[latency:]
                if sys.byteorder != "little":
                    pcm.byteswap()
                path = Path(root) / f"{lane}.wav"
                with wave.open(str(path), "wb") as out:
                    out.setparams((1, 2, rate, 0, "NONE", "NONE"))
                    out.writeframes(pcm.tobytes())
                with wave.open(str(path), "rb") as src:
                    require(
                        (
                            src.getnframes(),
                            src.getframerate(),
                            src.getnchannels(),
                            src.getsampwidth(),
                        )
                        == (length, rate, 1, 2)
                    )
                    samples = array("h", src.readframes(length))
                if sys.byteorder != "little":
                    samples.byteswap()
                require([i for i, x in enumerate(samples) if x] == oracle)
                stems.append(samples)
            summed = [a + b for a, b in zip(*stems, strict=True)]
            require(max(summed) == 3000 and sum(summed) == 3000 * len(beats))
            hashes.append(
                [
                    hashlib.sha256((Path(root) / f"{k}.wav").read_bytes()).hexdigest()
                    for k in range(2)
                ]
            )
    require(hashes[0] == hashes[1] == hashes[2])
    return {
        "rate": rate,
        "frames": length,
        "onsets": positions,
        "maxMidiGridDifferenceSamples": max(
            abs(a - b) for a, b in zip(positions, via_midi, strict=True)
        ),
        "alignmentErrorSamples": 0,
        "identicalBlocks": [64, 257, 1024],
        "wavHashes": hashes[0],
    }


if __name__ == "__main__":
    print(
        json.dumps(
            {
                "platform": platform.system(),
                "machine": platform.machine(),
                "python": platform.python_version(),
                "stimulus": "synthetic impulses",
                "runs": [test(r) for r in (44100, 48000)],
            },
            indent=2,
        )
    )
