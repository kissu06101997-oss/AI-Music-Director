"""Original bounded offline modal and electronic voices. Optional local NumPy."""

import hashlib
import importlib
import io
import wave
from fractions import Fraction as F
from functools import lru_cache

from .cine_data import BANK, RATE
from .cine_voices import HEADS
from .score import ensure, fingerprint

np = importlib.import_module("numpy")
TAU = 2 * np.pi


def preflight(cap):
    for z in cap["zones"]:
        p = BANK / z["sha"]
        ensure(
            p.is_file()
            and not p.is_symlink()
            and p.stat().st_size < 32000000
            and hashlib.sha256(p.read_bytes()).hexdigest() == z["digest"],
            "missing or changed zone " + z["path"],
        )


@lru_cache(maxsize=64)
def sample(blob, digest, start):
    data = (BANK / blob).read_bytes()
    ensure(hashlib.sha256(data).hexdigest() == digest, "sample identity")
    with wave.open(io.BytesIO(data)) as w:
        rate = w.getframerate()
        nch = w.getnchannels()
        width = w.getsampwidth()
        ensure(
            rate in (44100, 48000) and nch in (1, 2) and width in (2, 3), "bank format"
        )
        w.setpos(start)
        raw = w.readframes(rate * 6)
    if width == 3:
        q = np.frombuffer(raw, "u1").reshape(-1, 3).astype("i4")
        sig = ((q[:, 0] << 8) + (q[:, 1] << 16) + (q[:, 2] << 24)).astype("f")
    else:
        sig = np.frombuffer(raw, "<i2").astype("f")
    sig = sig.reshape(-1, nch).mean(axis=1)
    peak = np.max(abs(sig))
    ensure(peak > 0, "empty source")
    return sig / peak, rate


def sampled(cap, e, t, hz):
    zones = [z for z in cap["zones"] if z["art"] == e["gesture"]]
    root = min(zones, key=lambda z: abs(e["pitch"] - z["pitch"]))["pitch"]
    pool = [z for z in zones if z["pitch"] == root]
    if cap["id"] == "Upright":
        pool = list(reversed(pool))
    pos = np.arange(len(t)) * 2 ** ((e["pitch"] - root) / 12)

    def read(z):
        sig, rate = sample(z["sha"], z["digest"], z["start"])
        return np.interp(pos * (rate / hz), np.arange(len(sig)), sig, right=0)

    if len(pool) >= 4 or e["gesture"] == "hit":
        if len(pool) >= 4:
            pool = pool[:2] if e["velocity"] < 85 else pool[-2:]
        z = pool[e["ordinal"] % len(pool)]
        return read(z), {"zones": [z["digest"]], "root": root}
    w = min(1, max(0, (e["velocity"] - 48) / 56)) if len(pool) > 1 else 0
    x = read(pool[0])
    if w:
        x = (1 - w) * x + w * read(pool[-1])
    return x, {
        "zones": [pool[0]["digest"]] + ([pool[-1]["digest"]] if w else []),
        "root": root,
        "blend": w,
    }


def modal(name, e, t, rng):
    base, ratios, tail, _, _ = HEADS[name]
    f = float(base)
    act = e["gesture"]
    radius = e["position"] / 1000
    muted = act in ("mute", "closed", "damp", "stop", "Ke", "Ta", "Te", "muted", "slap")
    bass = act in ("bass", "Ge", "mouth")
    if bass:
        f *= 0.58
    if name == "Ghatam" and act == "mouth":
        f = 124
    if name == "Tabla" and act == "Tin":
        f *= 1.14
    if name == "Thavil" and e["effector"] == "stick":
        f *= 0.76
    if name == "Dhol" and e["effector"] == "trebleStick":
        f *= 1.68
    if name == "Dappu" and e["effector"] == "light":
        radius = max(0.67, radius)
    contact = 0.35 if muted else 1
    pitch = f * (t + 0.0008 * (1 - np.exp(-55 * t)))
    if act in ("pressure", "rub"):
        pitch += f * 0.045 * np.sin(17 * t) * t
    sig = 0 * t
    for i, r in enumerate(ratios):
        g = (
            (1 - 0.65 * radius)
            if not i
            else (0.16 + 0.7 * radius) * e["velocity"] / 110 / i
        )
        sig += g * np.sin(TAU * pitch * r) * np.exp(-(i + 1.7) * t / (tail * contact))
    if name == "Tabla" and act in ("Dha", "Dhin"):
        sig += 0.88 * np.sin(TAU * 113 * t) * np.exp(-12 * t)
    if act == "rub":
        sig += 0.24 * np.sin(2 * TAU * pitch) * np.exp(-7 * t)
    noise = rng.standard_normal(len(t))
    sig += noise * (0.08 + 0.18 * radius) * np.exp(-240 * t)
    if name == "Kanjira":
        sig += 0.07 * np.diff(noise, prepend=0) * np.exp(-35 * t)
    return sig, {"excitationHz": f, "damping": contact, "radius": radius}


def electronic(name, e, t, rng, hz):
    a = e["gesture"]
    f = 440 * 2 ** ((e["pitch"] - 69) / 12)
    u = t / max(t[-1], 0.001)
    x = TAU * f * t
    if a in ("meend", "gamaka"):
        curve = [
            (float(F(p["at"]) / F(e["duration"])), p["value"])
            for p in e["points"]
            if p["control"] == "bend"
        ]
        bend = np.interp(np.clip(t * hz / (e["end"] - e["start"]), 0, 1), *zip(*curve))
        x = TAU * f * np.cumsum(2 ** (bend / (8192 * 6))) / hz
    env = 1 - np.exp(-90 * t)
    if name == "BassGuitar":
        # Fractional delay loop with frequency-dependent losses.
        delay = hz / f
        n = int(delay)
        z = np.empty(len(t) + n)
        z[:n] = rng.uniform(-1, 1, n)
        fraction = delay - n
        for j in range(n, len(t) + 1, n):
            v = z[j - n : j]
            z[j : j + n] = 0.988 * ((1 - fraction) * v + fraction * np.roll(v, 1))
        y = z[: len(t)] * 0.64 + np.sin(x) * np.exp(-3 * t) * 0.52
    elif a in ("sweep", "impact", "drop"):
        v = TAU * (f * t + 3 * (1 - np.exp(-50 * t)))
        if a == "drop":
            v = TAU * (32 * t + 23 * (1 - np.exp(-4 * t)))
        y = np.sin(v) * np.exp(-(14 if a == "sweep" else 4) * t)
        if a == "impact":
            y += 0.29 * rng.normal(size=len(t)) * np.exp(-14 * t)
    elif a == "sine":
        y = (np.sin(x) + 0.25 * np.sin(2 * x)) * (1 - np.exp(-38 * t))
    elif a in ("pluck", "bridge", "tine", "meend", "gamaka"):
        twang = 4 if name in ("Veena", "Tanpura") else 1.6
        y = np.sin(x + twang * np.exp(-22 * t) * np.sin(x * 2.01)) * np.exp(
            -t * (1.6 if a == "bridge" else 4)
        )
        y += 0.28 * np.sin(x * 2.004) * np.exp(-7 * t)
        if a == "bridge":
            y += 0.28 * np.tanh(3 * np.sin(1.001 * x))
    elif a in ("haze", "riser", "swell", "whoosh", "noise", "metal"):
        n = rng.normal(size=len(t))
        y = np.diff(n, prepend=0) * 0.26
        if a in ("noise", "metal"):
            y *= np.exp(-(38 if a == "noise" else 6) * t)
        else:
            y = np.convolve(n, np.ones(24) / 24, "same") + 0.16 * np.sin(
                x * (0.5 + 0.6 * u)
            )
            y *= (
                u**2
                if a == "riser"
                else np.sin(np.pi * u) ** (5 if a == "whoosh" else 1)
            )
    elif a == "formant":
        y = (
            sum(
                np.sin(x * i)
                * sum(np.exp(-(((f * i - c) / 150) ** 2)) for c in (740, 1180, 2650))
                for i in range(1, 18)
            )
            * 0.25
            * env
        )
    elif a == "ensemble" or a == "drone":
        y = (
            (np.sin(x) + np.sin(x * 1.003) + 0.5 * np.sin(x * 1.5))
            * 0.42
            * (1 - np.exp(-6 * t))
        )
    elif a == "fm":
        y = np.sin(x + 1.7 * np.exp(-8 * t) * np.sin(2 * x)) * env
    elif a == "drawbar":
        y = (np.sin(x) + 0.44 * np.sin(2 * x) + 0.35 * np.sin(3 * x)) * env
    else:
        # Smooth a time-varying harmonic cutoff without an unstable feedback filter.
        y = (
            sum(
                np.sin(x * i) / i * np.exp(-i * (0.08 + u * 0.54))
                for i in range(1, 14, 2 if a == "square" else 1)
            )
            * env
        )
        if a == "drive":
            y = np.tanh(2 * y)
        if a == "gate":
            y *= np.exp(-9 * t)
    return y, {"oscillator": a, "frequency": round(f, 5)}


def perform(cap, events, frames, gaps, cancelled=lambda: False, *, hz=RATE):
    ensure(hz in (44100, 48000) and 0 < frames <= hz * 260, "render limits")
    pcm = np.zeros(frames, "<f4")
    log = []
    for index, ev in enumerate(events):
        if cancelled():
            raise InterruptedError("render cancelled")
        e = dict(ev, ordinal=index)
        start = e["start"]
        stop = min(
            frames,
            e["end"]
            + int(
                hz
                * (
                    0.55
                    if cap["family"] == "percussion"
                    else 0.22
                    if cap["backend"] != "synthesis"
                    else 0.075
                )
            ),
        )
        for left, right in gaps:
            ensure(not left <= start < right, "hit in general pause")
            if start < left:
                stop = min(stop, left)
        ensure(0 <= start < e["end"] <= stop, "render boundary")
        t = np.arange(stop - start) / hz
        rng = np.random.default_rng(int(fingerprint([e["note"], cap["id"]])[:12], 16))
        if cap["backend"] == "sample":
            x, state = sampled(cap, e, t, hz)
        elif cap["backend"] == "modal":
            x, state = modal(cap["id"], e, t, rng)
        else:
            x, state = electronic(cap["id"], e, t, rng, hz)
        curve = [
            (float(F(p["at"]) / F(e["duration"])), p["value"])
            for p in e["points"]
            if p["control"] == "cc11"
        ]
        if curve:
            x *= np.interp(t * hz / (e["end"] - start), *zip(*curve)) / 127
        release = stop - e["end"]
        fade = max(release, min(720, len(t) // 3))
        x *= np.minimum(1, t * 1300) * np.clip(
            (len(t) - 1 - np.arange(len(t))) / fade, 0, 1
        )
        x *= 0.25 * (e["velocity"] / 110) ** 1.32
        peak = float(np.max(abs(x)))
        ensure(np.isfinite(peak) and peak > 0.00001, "silent or invalid note")
        pcm[start:stop] += x
        log.append(
            dict(
                e,
                appliedFrame=start,
                releaseFrame=stop,
                peak=round(peak, 7),
                state=state,
            )
        )
    ensure(np.isfinite(pcm).all() and np.max(abs(pcm)) < 1, "invalid or clipped seat")
    return pcm, log
