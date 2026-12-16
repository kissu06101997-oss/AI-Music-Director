"""Limited editable dry buses and shared room. No plugins or user filter strings."""

import math
import shutil
import struct
from graphlib import TopologicalSorter

from .build_audio import binary
from .director import fields, integer
from .inventory import sha
from .render import broadcast
from .score import ensure, fingerprint
from .store import child
from .workers import run_worker

BUSES = ("Foreground", "Bed", "Room", "Premaster")


def template(manifest):
    tracks = {}
    frames = manifest["mix"]["frames"]
    for name in sorted(manifest["parts"]):
        lead = name in ("Veena", "Violin", "Piano")
        scale = {
            "Bass": 1.25,
            "Cello": 0.85,
            "Tabla": 0.66,
            "Synth": 0.62,
            "Veena": 1.03,
        }.get(name, 0.95)
        tracks[name] = {
            "bus": "Foreground" if lead else "Bed",
            "balance": 0,
            "tap": "pre" if lead else "post",
            "send": 0.12 if name == "Bass" else 0.32,
            "gain": [
                [0, scale * 0.84],
                [frames // 3, scale],
                [2 * frames // 3, scale * 1.08],
                [frames, scale * 0.86],
            ],
        }
    key = next(
        (k for k in ("Veena", "Violin", "Piano") if k in tracks), next(iter(tracks))
    )
    return {
        "schema": "console/1.0",
        "tracks": tracks,
        "trigger": key,
        "target": "Bed",
        "depth": 0.24,
        "room": 0.64,
    }


def scalar(x, low, high):
    ensure(type(x) in (float, int) and low <= x <= high, "invalid gain")
    return x


def routing(graph, names, frames):
    fields(graph, "schema tracks trigger target depth room")
    ensure(
        graph["schema"] == "console/1.0"
        and set(graph["tracks"]) == set(names)
        and 1 <= len(names) <= 8
        and not set(names) & set(BUSES),
        "track set",
    )
    key = graph["trigger"]
    target = graph["target"]
    ensure(target in BUSES[:2] and key in names, "sidechain must use a dry input")
    # Taps are feed-forward and introduce zero processing latency. Room delay is intentional.
    deps: dict = {bus: [] for bus in BUSES[:3]}
    deps[target].append(key)
    deps["Premaster"] = list(BUSES[:3])
    lines = [
        len(names),
        names.index(key),
        BUSES.index(target),
        scalar(graph["depth"], 0, 1),
        scalar(graph["room"], 0, 1),
    ]
    for name in names:
        t = graph["tracks"][name]
        fields(t, "bus balance send tap gain")
        ensure(t["bus"] in BUSES[:2] and t["tap"] in ("pre", "post"), "routing")
        deps[t["bus"]].append(name)
        deps["Room"].append(name)
        points = t["gain"]
        ensure(
            type(points) is list
            and 2 <= len(points) <= 128
            and points[0][0] == 0
            and points[-1][0] == frames,
            "gain span",
        )
        lines.extend(
            [
                BUSES.index(t["bus"]),
                int(t["tap"] == "pre"),
                scalar(t["send"], 0, 1),
                scalar(t["balance"], -1, 1),
                len(points),
            ]
        )
        prev = -1
        for at, value in points:
            prev = integer(at, prev + 1, frames)
            lines.extend([at, scalar(value, 0, 3)])
    tuple(TopologicalSorter(deps).static_order())
    return " ".join(map(str, [frames, *lines]))


def unpack(src, dst, frames, expected):
    # Accept only studio float BWF v1, exact format, channels, reference and length.
    with src.open("rb") as f:
        size = frames * 8
        header = f.read(12)
        ensure(
            header == struct.pack("<4sI4s", b"RIFF", src.stat().st_size - 8, b"WAVE"),
            "container",
        )
        for label, n in [(b"bext", 602), (b"fmt ", 18), (b"fact", 4), (b"data", size)]:
            ensure(f.read(8) == struct.pack("<4sI", label, n), "chunk order")
            if label == b"data":
                break
            data = f.read(n)
            if label == b"bext":
                ensure(data[338:346] == bytes(8), "time reference")
            elif label == b"fmt ":
                ensure(
                    data == struct.pack("<HHIIHHH", 3, 2, 48000, 384000, 8, 32, 0),
                    "format",
                )
            else:
                ensure(data == struct.pack("<I", frames), "duration")
        with dst.open("xb") as out:
            shutil.copyfileobj(f, out)
    ensure(dst.stat().st_size == size and sha(dst) == expected, "PCM mismatch")


def mix(p, manifest, graph, stage, build, job):
    p.need("WRITE_AUDIO")
    p.need("CONTROL_PLUGINS")
    names = sorted(manifest["parts"])
    frames = integer(manifest["mix"]["frames"], 2, 604 * 48000)
    (stage / "routing").write_text(routing(graph, names, frames), encoding="ascii")
    for i, name in enumerate(names):
        key = manifest["receipt"]["stems"][name]
        src = child(p.blobs, key)
        ensure(sha(src) == key, "source mismatch")
        unpack(src, stage / f"in{i}", frames, manifest["parts"][name]["qc"]["pcm"])
    exe, info = binary(build, "console")
    elapsed = run_worker(p, exe, info["binary"], [], stage, job, timeout=120)
    peak, null, duck, tail, l, r = map(float, (stage / "stats").read_text().split())
    ensure(
        0 < peak < 1 and tail < 10 ** (-90 / 20) and null < 10 ** (-90 / 20),
        "unsafe mix",
    )
    pcm = {}
    for i, bus in enumerate(BUSES):
        raw = stage / f"bus{i}"
        ensure(raw.stat().st_size == frames * 8, "incomplete bus")
        pcm[bus] = sha(raw)
        broadcast(raw, stage / (bus + ".wav"), 48000, job)
    return {
        "graph": fingerprint(graph),
        "worker": info,
        "frames": frames,
        "pcm": pcm,
        "peak": peak,
        "residualPeakDB": 20 * math.log10(max(null, 1e-12)),
        "maxReduction": duck,
        "lastTwoSeconds": tail,
        "dc": [l, r],
        "wallMs": elapsed,
    }
