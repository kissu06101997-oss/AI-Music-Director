"""Local candidate mastering only. Meter qualification is build-specific."""

import json
import math
import shutil
import subprocess
import wave
from pathlib import Path

from .inventory import sha
from .listening import meter
from .score import ensure

TOOLS = {
    "ffmpeg": "57c56e369d5b4873b4d93fc1a1d833cb7cd8bc9325c14b05c34ce60b22842d8a",
    "ffprobe": "afe05347caaabe479b3c4eae71992b6ec1e11c57266a1d665deb0f9fe9847208",
}
PROFILE = "broadcast-stereo-48/1.0"


def tool(name):
    location = shutil.which(name)
    ensure(location and sha(Path(location)) == TOOLS[name], "unqualified meter build")
    return location


def gate(q):
    ensure(q["profile"] == PROFILE, "profile")
    ensure(q["rights"] is True and q["provenance"] is True, "authority")
    ensure(q["tools"] == TOOLS, "meter")
    ensure(q["frames"] == q["expected"] and q["frames"] > 0, "duration")
    ensure(q["container"] == ["wav", "pcm_s24le", 48000, 2, 24], "format")
    ensure(
        q["dropouts"] == 0 and q["origin"] == 0 and q["complete"] is True, "alignment"
    )
    ensure(q["residualPeakDB"] < -90 and math.isfinite(q["residualPeakDB"]), "null")
    ensure(q["invalid"] == 0 and 0 < q["peak"] < 1, "samples")
    ensure(abs(q["integratedLUFS"] + 23) <= 0.5, "loudness")
    ensure(math.isfinite(q["truePeakDBTP"]) and q["truePeakDBTP"] <= -1, "true peak")


def measure_delivery(path):
    data = json.loads(
        subprocess.check_output(
            [
                tool("ffprobe"),
                "-v",
                "error",
                "-protocol_whitelist",
                "file",
                "-f",
                "wav",
                "-show_entries",
                "stream=duration_ts,sample_rate,channels,codec_name,bits_per_sample:format=format_name",
                "-of",
                "json",
                path,
            ],
            timeout=30,
        )
    )
    ensure(len(data["streams"]) == 1, "stream count")
    info = data["streams"][0]
    with wave.open(str(path)) as f:
        frames = f.getnframes()
        ensure(
            (f.getnchannels(), f.getsampwidth(), f.getframerate()) == (2, 3, 48000)
            and frames == info["duration_ts"],
            "readback",
        )
        # Integer samples are finite. Check exact rails and truncation on decoded bytes.
        payload = f.readframes(frames)
        ensure(len(payload) == frames * 6, "truncated master")
    rails = any(
        rail in payload and any(i % 3 == 0 for i in occurrences(payload, rail))
        for rail in (b"\xff\xff\x7f", b"\x00\x00\x80")
    )
    return {
        "container": [
            data["format"]["format_name"],
            info["codec_name"],
            int(info["sample_rate"]),
            info["channels"],
            info["bits_per_sample"],
        ],
        "frames": frames,
        "invalid": int(rails),
        **meter(path),
    }


def occurrences(payload, token):
    pos = payload.find(token)
    while pos >= 0:
        yield pos
        pos = payload.find(token, pos + 1)


def master(source, stage, console, manifest, rights, provenance):
    ffmpeg = tool("ffmpeg")

    def process(src, dst, filters, codec):
        subprocess.run(
            [
                ffmpeg,
                "-nostdin",
                "-v",
                "error",
                "-n",
                "-protocol_whitelist",
                "file",
                "-f",
                "wav",
                "-i",
                src,
                "-map_metadata",
                "-1",
                "-af",
                filters,
                "-ar",
                "48000",
                "-c:a",
                codec,
                dst,
            ],
            timeout=90,
            check=True,
        )

    clean = stage / "dc.wav"
    process(source, clean, "highpass=f=18:p=2", "pcm_f32le")
    before = meter(clean)
    gain = -23 - before["integratedLUFS"]
    ensure(abs(gain) <= 30, "gain staging")
    filters = [f"volume={gain}dB:precision=double"]
    if before["truePeakDBTP"] + gain > -1.1:
        filters.extend(
            ["aresample=192000", "alimiter=limit=0.83:level=false:latency=true"]
        )
    filters.append(
        "aresample=48000:osf=s32:output_sample_bits=24:dither_method=triangular"
    )
    delivery = stage / "Master.wav"
    process(clean, delivery, ",".join(filters), "pcm_s24le")
    q = dict(
        profile=PROFILE,
        tools=TOOLS,
        filters=["highpass=f=18:p=2", *filters],
        cleanMeter=before,
        expected=console["frames"],
        origin=int(manifest["receipt"]["start"]),
        dropouts=manifest["receipt"]["dropouts"],
        complete=set(manifest["receipt"]["stems"])
        == set(manifest["parts"]) | {"Reference"},
        rights=rights,
        provenance=provenance,
        peak=console["peak"],
        residualPeakDB=console["residualPeakDB"],
        **measure_delivery(delivery),
    )
    gate(q)
    return q
