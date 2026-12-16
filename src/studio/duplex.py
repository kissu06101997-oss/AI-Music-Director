"""Explicit owner-only device lab. No implicit microphone or system capture."""

import array
import os
import platform
import subprocess

from .build_audio import binary, compile_native
from .inventory import sha
from .render import broadcast
from .score import ensure
from .store import child, uid
from .workers import run_worker

HEADER = "7e4f3f13c8fe66df2080ac3dd12a89193e3c2463cb7f067c798abd7331cd8ee6"


def build_device(sdk, build):
    ensure(sha(sdk / "miniaudio.h") == HEADER, "missing reviewed miniaudio.h")
    flags = (
        ["/I" + str(sdk.resolve())]
        if os.name == "nt"
        else ["-I" + str(sdk.resolve()), "-pthread"]
    )
    if platform.system() == "Linux":
        flags += ["-ldl"]
    return compile_native(build, "device", flags)


def devices(build):
    exe, _ = binary(build, "device")
    return (
        subprocess.check_output([exe], timeout=15).decode(errors="replace").splitlines()
    )


def measure(folder):
    pos = 0
    durations = []
    for line in (folder / "timing.csv").read_text().splitlines():
        start, n, _, ns = map(int, line.split(","))
        ensure(start == pos and 0 < n <= 256, "capture gap")
        pos += n
        durations.append(ns)
    ensure(
        pos == 600 * 48000 and (folder / "take.raw").stat().st_size == pos * 8,
        "capture length",
    )
    return {"frames": pos, "p99ms": sorted(durations)[len(durations) * 99 // 100] / 1e6}


def analyze(folder):
    result = measure(folder)
    offsets = []
    with (folder / "take.raw").open("rb") as src:
        for _ in range(600):
            chunk = array.array("f", src.read(48000 * 8))[::2]
            peak = max(chunk)
            ensure(0.01 < peak < 0.99, "no digital return")
            offsets.append(chunk.index(peak) - 24000)
    result.update(
        calibration=offsets[0],
        maxResidual=max(abs(x - offsets[0]) for x in offsets),
        drift=offsets[-1] - offsets[0],
    )
    return result


def capture(p, build, mode, output, source):
    for cap in ["CONTROL_PLUGINS", "WRITE_AUDIO", "EXPORT_FILES"]:
        p.need(cap)
    if not p.grant.human:
        raise PermissionError("device operator required")
    ensure(
        mode in ("loopback", "monitor") and source and output,
        "explicit routing required",
    )
    exe, record = binary(build, "device")
    key = uid()
    root = child(p.path, key)
    root.mkdir()
    run_worker(p, exe, record["binary"], [mode, output, source], root, key, timeout=630)
    p.need("EXPORT_FILES")
    report = analyze(root) if mode == "loopback" else measure(root)
    report["take"] = broadcast(root / "take.raw", root / "take.wav", 48000, key)
    report["id"] = key
    return report
