"""Dedicated production qualification on a reviewed desktop. No device access."""

import array
import json
import math
import platform
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory

from studio.audio_service import BUILD, LAB
from studio.build_audio import binary
from studio.contracts import digest, encode
from studio.ensemble import point
from studio.inventory import sha
from studio.render import PROFILES, compile_part, print_part, profile
from studio.score import blank, fingerprint, note, part
from studio.store import Project, owner

HZ = 48000
OUT = Path("docs/validation")


def save(name, data):
    (OUT / (name + ".json")).write_text(
        json.dumps(data, indent=2, allow_nan=False) + "\n",
        encoding="utf-8",
        newline="\n",
    )


def rms(data):
    return math.sqrt(math.fsum(x * x for x in data) / len(data))


def db(value):
    return 20 * math.log10(max(value, 1e-12))


def mono(raw):
    return array.array("f", raw)[::2]


def pitch(a):
    crossings = [
        i - 1 - a[i - 1] / (a[i] - a[i - 1])
        for i in range(1, len(a))
        if a[i - 1] <= 0 < a[i]
    ]
    return HZ * (len(crossings) - 1) / (crossings[-1] - crossings[0])


def calibration():
    s = blank()
    s["bars"] = 5
    holds = []
    for i, v in enumerate([0, 2048, -2048, 4096, 0]):
        for x in [0, 7]:
            from fractions import Fraction

            holds.append(point("bend", Fraction(8 * i + x, 10), v))
    s["parts"] = [
        dict(
            part("Synth"),
            notes=[
                note("A", 0, 2, 69, velocity=48),
                note("B", 4, 2, 69, 2, velocity=96),
                note("C", 8, 2, 69, 3, technique="staccato"),
                note("D", 12, 2, 69, 4, technique="tenuto"),
                note("E", 16, 4, 69, 5, points=holds),
            ],
        )
    ]
    return s


def benchmark():
    s = calibration()
    voice = s["parts"][0]
    _, worker = binary(BUILD)
    plan = compile_part(s, voice, HZ, profile("Synth"), worker["binary"])

    def once(job):
        with (
            TemporaryDirectory() as root,
            Project(root, "Lab", owner("Lab"), True) as p,
        ):
            stage = p.path / "stage"
            data = print_part(
                p, BUILD, LAB, stage, s, voice, plan, str(job), lambda: False
            )
            result = mono((stage / "audio.raw").read_bytes()) if job == 0 else None
            return data, result

    outputs = []
    for n in [1, 2, 4]:
        with ThreadPoolExecutor(max_workers=n) as pool:
            for trial in ("first", "repeat"):
                start = time.perf_counter()
                runs = list(pool.map(once, range(n)))
                elapsed = time.perf_counter() - start
                outputs.append(
                    {
                        "workers": n,
                        "trial": trial,
                        "seconds": elapsed,
                        "runs": [r[0] for r in runs],
                    }
                )
    hashes = {r["pcm"] for row in outputs for r in row["runs"]}
    assert len(hashes) == 1
    a = runs[0][1]

    def span(t, d):
        return a[round(t * HZ) : round((t + d) * HZ)]

    def ending(t):
        return max(i for i, x in enumerate(span(t, 2)) if abs(x) > 1e-4)

    f = pitch(span(0.25, 0.5))
    measured = []
    for i, cents in enumerate([0, 50, -50, 100, 0]):
        hz = pitch(span(8 + i * 0.4 + 0.08, 0.21))
        measured.append(
            {
                "targetCents": cents,
                "Hz": hz,
                "errorCents": 1200 * math.log2(hz / 440) - cents,
            }
        )
    delta = db(rms(span(2.25, 0.5)) / rms(span(0.25, 0.5)))
    assert (
        abs(1200 * math.log2(f / 440)) <= 5
        and max(abs(m["errorCents"]) for m in measured) <= 10
    )
    assert delta >= 3 and ending(4) < ending(6)
    return {
        "worker": worker,
        "clock": "48 kHz offline, 256-frame blocks",
        "method": "first and repeat in fresh processes, OS file cache uncontrolled",
        "cacheMisses": None,
        "deviceUnderruns": None,
        "streamingStress": None,
        "score": fingerprint(s),
        "trials": outputs,
        "pcmClasses": len(hashes),
        "calibration": {
            "oscillatorA4Hz": f,
            "staccatoEnd": ending(4),
            "tenutoEnd": ending(6),
            "dynamicDeltaDB": delta,
            "pitchPoints": measured,
        },
    }


def independent(folder, revision):
    base = folder / "Original"
    version = folder / revision
    manifest = json.loads((version / "manifest.json").read_bytes())
    plans = json.loads((version / "plans.json").read_bytes())
    media = {}
    for name, h in manifest["receipt"]["stems"].items():
        path = version / (name + ".wav")
        if not path.exists():
            path = base / path.name
        assert sha(path) == h
        meta = json.loads(
            subprocess.check_output(
                [
                    "ffprobe",
                    "-v",
                    "error",
                    "-show_entries",
                    "stream=duration_ts,sample_rate,channels,codec_name,bits_per_sample:format_tags=time_reference",
                    "-of",
                    "json",
                    path,
                ]
            )
        )
        assert meta["streams"] == [
            {
                "sample_rate": "48000",
                "channels": 2,
                "duration_ts": 4032000,
                "codec_name": "pcm_f32le",
                "bits_per_sample": 32,
            }
        ]
        assert meta["format"]["tags"]["time_reference"] == "0"
        raw = subprocess.check_output(
            ["ffmpeg", "-v", "error", "-i", path, "-f", "f32le", "pipe:1"]
        )
        result = (
            manifest["mix"] if name == "Reference" else manifest["parts"][name]["qc"]
        )
        assert (
            digest(raw) == result["pcm"]
            and 0 < result["peak"] < 1
            and result["last2sPeak"] < 0.00003163
        )
        media[name] = array.array("f", raw)
    maximum = 0.0
    summed = media.pop("Reference")
    for frame in zip(summed, *media.values(), strict=True):
        maximum = max(maximum, abs(frame[0] - math.fsum(frame[1:])))
    assert db(maximum) < -90
    regions = {}
    for name, stereo in media.items():
        a = stereo[::2]
        voices = plans[name]["voices"]
        on = voices[0]["fields"][0]
        delay = next(
            (
                i
                for i in range(0, HZ // 2, 48)
                if rms(a[on + i : on + i + 240]) > 10 ** (-45 / 20)
            ),
            None,
        )
        windows = [a[v["fields"][0] : v["fields"][1]] for v in voices]
        quiet = []
        for v, w in zip(voices, windows, strict=True):
            # Exclude attack and intentional release windows.
            for j in range(9600, len(w) - 4800, 4800):
                if db(rms(w[j : j + 4800])) < -80:
                    quiet.append(v["note"])
        regions[name] = {
            "onsetFrame": on,
            "first5msWindowDelay": delay,
            "limitFrames": 14400 if name in ("Cello", "Violin") else 480,
            "minGateRmsDB": db(min(map(rms, windows))),
            "minGatePeakDB": db(min(max(map(abs, w)) for w in windows)),
            "unexpectedQuiet": quiet,
            "maxSMFTickError": plans[name]["maxSMFTickError"],
        }
        region = regions[name]
        assert delay is not None and delay <= region["limitFrames"]
        assert (
            region["minGateRmsDB"] > -60 and region["minGatePeakDB"] > -40 and not quiet
        )
    return {
        "format": "FFprobe and FFmpeg float32 decode verified 9 files, stereo 48000 Hz, 4032000 frames, time reference 0",
        "residualPeakDB": db(maximum),
        "regions": regions,
        "mix": manifest["mix"],
        "stems": {k: r["qc"] for k, r in manifest["parts"].items()},
    }


def main(folder):
    save("PHASE_5_BENCHMARK", benchmark())
    audio = {v: independent(folder, v) for v in ["Original", "Revised"]}
    before, after = [
        mono((folder / v / "Cello.wav").read_bytes()[-4032000 * 8 :])
        for v in ["Original", "Revised"]
    ]
    left, right = 1920000, 2880000
    assert (
        before[:left] == after[:left]
        and before[right + 96000 :] == after[right + 96000 :]
    )
    change = db(
        rms([x - y for x, y in zip(before[left:right], after[left:right], strict=True)])
    )
    assert change > -60
    save(
        "PHASE_5_AUDIO",
        dict(audio, celloDifferenceDB=change, platform=platform.platform()),
    )
    for name, target in [
        ("comparison", "PHASE_5_REVISION"),
        ("twin", "PHASE_5_TWIN"),
        ("files", "PHASE_5_OUTPUTS"),
    ]:
        save(target, json.loads((folder / (name + ".json")).read_text()))
    print(encode({"revisions": len(audio), "delta": change, "parts": len(PROFILES)}))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
