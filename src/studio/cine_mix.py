"""Private aligned stereo candidates. Group stems sum to the floating premaster."""

import math
import struct
import time
import wave
from pathlib import Path
from tempfile import TemporaryDirectory

from .audio_service import read_json, store_file, store_json
from .cine_data import RATE, check_sources, clearance
from .cine_dsp import np, perform, preflight
from .cine_voices import registry
from .cinema import authority, reopen
from .director import ROLES, approved, commit, existing
from .inventory import sha
from .mastering import master, tool
from .score import ensure, fingerprint
from .store import child
from .timing import musical


def db(value):
    return round(20 * math.log10(max(float(value), 1e-10)), 4)


def rms(x):
    return math.sqrt(float(np.mean(x * x, dtype="d")))


def floating(path, x):
    ensure(np.isfinite(x).all() and np.max(abs(x)) < 1, "group overload")
    with path.open("xb") as f:
        f.write(
            struct.pack(
                "<4sI4s4sIHHIIHHH4sII4sI",
                b"RIFF",
                50 + x.nbytes,
                b"WAVE",
                b"fmt ",
                18,
                3,
                2,
                RATE,
                RATE * 8,
                8,
                32,
                0,
                b"fact",
                4,
                len(x),
                b"data",
                x.nbytes,
            )
        )
        x.tofile(f)


def mono(path, frames):
    with wave.open(str(path)) as f:
        ensure(
            (f.getnframes(), f.getnchannels(), f.getsampwidth(), f.getframerate())
            == (frames, 1, 2, RATE),
            "dry alignment",
        )
        v = np.frombuffer(f.readframes(frames), "<i2").astype("f") / 32768
    ensure(len(v) == frames and np.any(v), "invalid dry stem")
    return v


def print_seats(p, stage, rows, caps, events, frames, gaps, cache, cancelled):
    out = {}
    for r in rows:
        k = r["seat"]
        c = caps[r["instrument"]]
        token = fingerprint(["mono/1", np.__version__, r, events[k], frames, gaps])
        if cancelled():
            raise InterruptedError("cancelled")
        path = stage / (k + ".wav")
        if k in cache and cache[k]["key"] == token:
            v = cache[k]
            source = child(p.blobs, v["audio"])
            ensure(
                sha(source) == v["audio"]
                and len(read_json(p, v["applied"])) == len(events[k]),
                "invalid freeze",
            )
            out[k] = dict(v, reused=True)
            continue
        x, log = perform(c, events[k], frames, gaps, cancelled)
        with wave.open(str(path), "wb") as f:
            f.setparams((1, 2, RATE, 0, "NONE", ""))
            f.writeframes(np.rint(x * 32767).astype("<i2").tobytes())
        out[k] = {
            "key": token,
            "audio": store_file(p, path),
            "applied": store_json(p, log),
            "reused": False,
            "peak": db(max(abs(float(x.min())), float(x.max()))),
            "rms": db(rms(x)),
            "contacts": len(log),
        }
    ensure(len({v["audio"] for v in out.values()}) == len(rows), "silent doubling")
    return out


def mix(p, stage, rows, stems, frames, gaps):
    def dry(k):
        return mono(child(p.blobs, stems[k]["audio"]), frames)

    gain = np.ones(frames, "f")
    for r in rows:
        if r["instrument"] == "Kick":
            v = dry(r["seat"])
            envelope = np.maximum.reduceat(abs(v), np.arange(0, frames, 480))
            for j in range(1, len(envelope)):
                envelope[j] = max(envelope[j], 0.9 * envelope[j - 1])
            gain *= np.interp(
                np.arange(frames),
                np.arange(len(envelope)) * 480,
                1 - np.minimum(0.48, 2 * envelope),
            )
    graph = {}
    total = np.zeros((frames, 2), "<f4")
    flat = np.zeros_like(total, dtype="<f8")
    wet = np.zeros_like(total)
    buses = {}

    def bus(name, x):
        path = stage / (name + ".wav")
        floating(path, x)
        y = np.fromfile(path, dtype="<f4", offset=58).reshape(frames, 2)
        ensure(np.array_equal(x, y), "bus readback")
        total[:] += y
        buses[name] = store_file(p, path)

    for family in sorted({r["section"] for r in rows}):
        group = np.zeros_like(total)
        for i, r in enumerate(rows):
            if r["section"] != family:
                continue
            k = r["seat"]
            x = dry(k)
            center = r["role"] == "anchor" or r["instrument"] in (
                "BigDrum",
                "Kick",
                "Snare",
            )
            pan = 0 if center else ((i * 7 % 13) - 6) / 10
            side = r["instrument"] in ("Sub", "SynthBass")
            if side:
                x *= gain
            level = {
                "hook": 0.84,
                "cycle": 0.70,
                "bed": 0.38,
                "lift": 0.47,
                "pulse": 0.67,
                "counter": 0.46,
            }.get(r["role"], 0.62)
            if r["instrument"] == "Sub":
                level = 0.34
            if r["instrument"] == "Kick":
                level = 0.94
            if r["instrument"] == "BigDrum":
                level = 1.05
            level *= min(1, 15 / len(rows))
            for a, b in gaps:
                x[a - 7200 : a - 4800] *= np.linspace(1, 0, 2400)
                x[a - 4800 : b] = 0
            graph[k] = {"pan": pan, "gain": level, "duck": side, "room": not center}
            for ch in range(2):
                y = x * (level * math.sqrt((1 + pan * (2 * ch - 1)) / 2))
                group[:, ch] += y
                flat[:, ch] += y
                if not center:
                    for d, g in [
                        (1337 + ch * 270, 0.133),
                        (3511 - ch * 445, 0.077),
                        (6331 + ch * 173, 0.044),
                    ]:
                        wet[d:, ch] += g * y[:-d]
        bus(family, group)
    for a, b in gaps:
        wet[a - 7200 : a - 4800] *= np.linspace(1, 0, 2400)[:, None]
        wet[a - 4800 : b] = 0
    flat += wet
    bus("Room", wet)
    residual = db(np.max(abs(flat - total)))
    ensure(residual < -90 and not total[-RATE:].any(), "null or tail")
    peak = float(np.max(abs(total)))
    ensure(0 < peak < 1, "premaster overload")
    floating(stage / "Reference.wav", total)
    l, r = total.T
    mono_sum = (l + r) * 0.5
    energy = rms(mono_sum)
    spectrum = (
        abs(
            np.fft.rfft(
                mono_sum[: len(mono_sum) // RATE * RATE].reshape(-1, RATE)
                * np.hanning(RATE),
                axis=1,
            )
        )
        ** 2
    )
    bands = [
        float(v)
        for v in (
            spectrum[:, :120].sum(),
            spectrum[:, 120:2500].sum(),
            spectrum[:, 2500:].sum(),
        )
    ]
    return {
        "schema": "cinematicBus/1.0",
        "frames": frames,
        "peak": peak,
        "residualPeakDB": residual,
        "roles": graph,
        "buses": buses,
        "reference": store_file(p, stage / "Reference.wav"),
        "crestDB": db(peak / rms(total)),
        "correlation": float(np.mean(l * r)) / (rms(l) * rms(r)),
        "monoRMS": db(energy),
        "maxStep": float(np.max(abs(np.diff(mono_sum)))),
        "bandShares": [round(x / sum(bands), 6) for x in bands],
        "pauseDB": [db(np.max(abs(total[a:b]))) for a, b in gaps],
        "duckMin": float(gain.min()),
    }


def pauses(path, gaps):
    stats = []
    with wave.open(str(path)) as f:
        for a, b in gaps:
            f.setpos(a)
            t = (
                np.frombuffer(f.readframes(b - a + RATE // 2), "u1")
                .reshape(-1, 2, 3)
                .astype("i4")
            )
            x = (
                np.max(
                    abs((t[:, :, 0] << 8) + (t[:, :, 1] << 16) + (t[:, :, 2] << 24)),
                    axis=1,
                )
                / 2147483648
            )
            pos = np.flatnonzero(x[b - a :] > 1e-3)
            stats.append(
                {
                    "start": a,
                    "end": b,
                    "peakDB": db(x[: b - a].max()),
                    "arrivalMS": float(pos[0]) / 48 if len(pos) else None,
                }
            )
    return stats


def render(p, base, key, *, revoked=(), cancelled=lambda: False):
    authority(p)
    p.need("WRITE_AUDIO")
    p.need("CONTROL_PLUGINS")
    token = fingerprint(["cinema-print", base])
    rec, s, plan, rows, events = reopen(p, base, revoked)
    if prev := existing(p, key, token):
        return prev
    p._base(base)
    if plan["style"]["sources"]:
        approved(p, base, "originality:" + rec["audit"])
    tool("ffmpeg")
    tool("ffprobe")
    caps = registry()
    used = [caps[k] for k in sorted({r["instrument"] for r in rows})]
    start = time.perf_counter()
    cpu = time.process_time()
    for c in used:
        preflight(c)
    load_time = time.perf_counter() - start
    end = musical(4 * plan["bars"], s["tempo"])
    frames = end + RATE * 4
    gaps = [
        (
            musical(x - int(plan["style"]["genre"] == "suspense"), s["tempo"]),
            musical(x + 1, s["tempo"]),
        )
        for x in plan["silences"]
    ]
    freeze = read_json(p, rec["previous"])["stems"] if rec.get("previous") else {}
    with TemporaryDirectory(dir=p.path) as tmp:
        stage = Path(tmp)
        stems = print_seats(
            p, stage, rows, caps, events, frames, gaps, freeze, cancelled
        )
        graph = mix(p, stage, rows, stems, frames, gaps)
        receipt = {"start": 0, "dropouts": 0, "stems": [*stems, "Reference"]}
        rights = {c["id"]: c["rights"] for c in used}
        qc = master(
            stage / "Reference.wav",
            stage,
            graph,
            {"receipt": receipt, "parts": list(events)},
            bool(rights),
            rec["score"] == fingerprint(s),
        )
        checks = pauses(stage / "Master.wav", gaps)
        ensure(all(g["peakDB"] < -70 for g in checks), "pause bleed")
        final = store_file(p, stage / "Master.wav")
        report = {
            "schema": "cinemaPrint/1.0",
            "base": base,
            "score": rec["score"],
            "stems": stems,
            "graph": graph,
            "master": final,
            "qc": qc,
            "rights": rights,
            "pauses": checks,
            "end": end,
            "wall": time.perf_counter() - start,
            "cpu": time.process_time() - cpu,
            "load": load_time,
        }
    if cancelled():
        raise InterruptedError("cancelled")
    clearance(used, revoked)
    check_sources(plan["style"]["sources"], revoked)
    with p.tx():
        p._base(base)
        for i, result in [(14, graph), (16, final), (19, qc)]:
            p._emit(
                "direction.completed",
                key,
                {
                    "role": ROLES[i],
                    "execution": "local offline",
                    "output": fingerprint(result),
                },
            )
    return commit(
        p, base, key, token, {"master.cinema": store_json(p, report)}, "mix.evaluated"
    )
