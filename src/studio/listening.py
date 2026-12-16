"""Offline listening aids. Polarity and offsets always require a known reference."""

import array
import math
import re
import subprocess

from .audio_service import read_json, receipt
from .inventory import sha
from .score import ensure, fingerprint
from .store import child

WINDOW = 4800


def correlation(x, y):
    energy = math.sqrt(math.sumprod(x, x) * math.sumprod(y, y))
    return math.sumprod(x, y) / energy if energy else 0.0


def diagnose(x, ref, channel="L", origin=0):
    ensure(len(x) == len(ref) and 0 < len(x) <= 48000 * 180, "analysis extent")
    issues = []
    for start in range(0, len(x), WINDOW):
        a = x[start : start + WINDOW]
        b = ref[start : start + WINDOW]
        end = start + len(a)
        lag = 0
        value = 0.0
        if not all(map(math.isfinite, a)):
            kind = "invalid"
        elif (value := max(map(abs, a))) >= 1:
            kind = "clip"
        elif max(map(abs, b)) > 0.001 and value < 0.00001:
            kind = "silence"
        elif a == b:
            continue
        else:
            value = correlation(a, b)
            if value < -0.98:
                kind = "polarity"
            elif value < 0.9 and len(a) > 256:
                # Sparse coarse correlation followed by a full-window confirmation.
                l = 64
                lag = max(
                    range(-l, l + 1),
                    key=lambda d: correlation(
                        a[l:-l:16], b[l - d : len(a) - l - d : 16]
                    ),
                )
                value = correlation(a[l:-l], b[l - lag : len(a) - l - lag])
                if not lag or value < 0.98:
                    continue
                kind = "offset"
            else:
                continue
        issues.append(
            {
                "kind": kind,
                "startFrame": origin + start,
                "endFrame": origin + end,
                "channel": channel,
                "lagFrames": lag,
                "value": value,
                "unit": "full scale"
                if kind in ("clip", "invalid", "silence")
                else "correlation",
            }
        )
    return issues


def meter(path):
    result = subprocess.run(
        [
            "ffmpeg",
            "-nostdin",
            "-hide_banner",
            "-nostats",
            "-protocol_whitelist",
            "file",
            "-f",
            "wav",
            "-i",
            str(path),
            "-af",
            "ebur128=peak=true",
            "-f",
            "null",
            "-",
        ],
        capture_output=True,
        timeout=90,
        check=True,
    )
    report = result.stderr.decode(errors="replace")
    summary = report.split("Summary:")[-1]

    def read(label):
        values = re.findall(label + r":\s*([-\d.]+) ", summary)
        ensure(values, "meter unavailable")
        return float(values[-1])

    windows = re.findall(r"\bM:\s*([-\d.]+)\s+S:\s*([-\d.]+)", report)
    ensure(windows, "insufficient signal")
    return {
        "integratedLUFS": read("I"),
        "truePeakDBTP": read("Peak"),
        "rangeLU": read("LRA"),
        "maxMomentaryLUFS": max(float(m) for m, s in windows),
        "maxShortLUFS": max(float(s) for m, s in windows),
    }


def draft_review(p, base):
    p.need("WRITE_AUDIO")
    m = receipt(p, base)
    ensure(m["receipt"]["rate"] == 48000, "analysis rate")
    files = m["receipt"]["stems"]

    def verified(name):
        path = child(p.blobs, files[name])
        ensure(sha(path) == files[name], "changed stem")
        return path

    loudness = meter(verified("Reference"))
    observations = {}
    plans = read_json(p, m["provenance"]["plans"])
    for name, row in m["parts"].items():
        attacks = plans[name]["voices"]
        frames = row["qc"]["frames"]
        features = []
        silence = []
        with verified(name).open("rb") as audio:
            header = audio.seek(0, 2) - frames * 8
            ensure(0 < header < 1024, "unexpected BWF size")
            # One attack window per scheduled note, including rests only within a gate.
            for event in attacks:
                on, off = event["fields"][:2]
                audio.seek(header + 8 * on)
                data = array.array("f")
                data.fromfile(audio, 2 * min(19200, off - on))
                rms = math.sqrt(math.sumprod(data, data) / len(data))
                if rms < 1e-5:
                    silence.append(
                        {
                            "note": event["note"],
                            "startFrame": on,
                            "endFrame": min(on + 19200, off),
                        }
                    )
                features.append(rms)
        observations[name] = {
            "peak": row["qc"]["peak"],
            "rms": row["qc"]["rms"],
            "quietAttacks": silence,
            "minAttackRMS": min(features),
            "source": files[name],
        }
    return {
        "revision": base,
        "source": m["score"],
        "dry": loudness,
        "parts": observations,
        "recommendations": [
            {"part": n, "action": "review quiet attacks"}
            for n, v in observations.items()
            if v["quietAttacks"]
        ],
        "requiresListening": True,
    }


def compare(before, after):
    ensure(before["parts"].keys() == after["parts"].keys(), "different instrumentation")
    return {
        "before": fingerprint(before),
        "after": fingerprint(after),
        "changed": [
            n
            for n, v in before["parts"].items()
            if v["source"] != after["parts"][n]["source"]
        ],
        "deltaLU": round(
            after["dry"]["integratedLUFS"] - before["dry"]["integratedLUFS"], 2
        ),
    }
