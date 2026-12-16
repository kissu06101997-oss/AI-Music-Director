"""Isolated musical study. No registration, networking, plugin or approval actions."""

import hashlib
import json
import platform
import sys
import time
import wave
from fractions import Fraction as F
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
from studio.director import interpret, proposals
from studio.listening import meter
from studio.mastering import tool
from studio.notation import export_xml, import_xml
from studio.score import blank, fingerprint, note, part, validate
from studio.smf import export_midi, import_midi
from studio.timing import musical

RATE = 48000
BLOBS = {
    "C3": "2f50c4afc81b078ba9d67d75212d398b5115bfe6",
    "F3": "5b5082d93eade6e6b4307b6e0ab75fe4e27501e4",
    "G3": "53ef5d48ac2c8263da2f6e70f73302e84e520227",
}
NAMES = ("FrameProxy", "Stick", "Kick", "Sub", "Trumpet", "Cello")


def sources():
    assets = {}
    for key, git_id in BLOBS.items():
        p = ROOT / ".local/b6" / f"Sum_SHTrumpet_stac_{key}_v3_rr1.wav"
        data = p.read_bytes()
        assert (
            hashlib.sha1(f"blob {len(data)}".encode() + bytes(1) + data).hexdigest()
            == git_id
        )
        assets[p.name] = hashlib.sha256(data).hexdigest()
    z = json.loads((ROOT / "src/studio/bank.json").read_text())["zones"]["Cello"]
    assets.update({Path(v["source"]).name: v["sha256"] for v in z if v["accent"]})
    audio = {}
    for name, digest in assets.items():
        p = (
            ROOT
            / (".local/b6" if name.startswith("Sum") else ".local/lab5/chamber")
            / name
        )
        assert hashlib.sha256(p.read_bytes()).hexdigest() == digest
        with wave.open(str(p)) as w:
            assert w.getnchannels() == 2 and w.getframerate() == 44100
            b = w.readframes(min(132300, w.getnframes()))
            if w.getsampwidth() == 3:
                q = np.frombuffer(b, "u1").reshape(-1, 3).astype("i4")
                a = ((q[:, 0] << 8) + (q[:, 1] << 16) + (q[:, 2] << 24)).astype(float)
            else:
                assert w.getsampwidth() == 2
                a = np.frombuffer(b, "<i2").astype(float)
            a = a.reshape(-1, 2).mean(axis=1)
            audio[name] = a / np.max(np.abs(a))
    return assets, audio


def plan():
    b = interpret(
        {
            "schema": "brief/1.0",
            "request": "mixed cinematic suspense to triumph",
            "bars": 12,
            "bpm": 144,
            "seed": 617,
            "arc": ["suspense", "urgent", "triumph"],
        }
    )
    direction = proposals(b)[0]
    s = blank()
    lines = {k: part(k) for k in NAMES}
    s.update(
        title="Signal at the gate",
        bars=12,
        tempo=[{"beat": "0/1", "bpm": "144/1"}],
        parts=list(lines.values()),
    )
    for i in range(12):
        scene = direction["sections"][i // 4]["mood"]

        def put(name, step, k, length, v, i=i, scene=scene):
            at = F(step, 4) + i * 4
            if 31 <= at < 32:
                return
            items = lines[name]["notes"]
            v = min(126, v + {"suspense": 0, "urgent": 6, "triumph": 14}[scene])
            items.append(
                note(name + str(len(items)), at, F(length, 4), k, i + 1, velocity=v)
            )

        for j in [0, 6, 12] if i < 2 else [0, 3, 6, 10, 12, 15]:
            put(
                "FrameProxy",
                j,
                48 if j in (0, 6, 12) else 52,
                1,
                108 if j % 6 == 0 else 72,
            )
        for j in [4, 11, 14] if i < 6 else [1, 4, 7, 9, 11, 13, 14, 15]:
            put("Stick", j, 76, 1, 82 if j in (4, 11) else 55)
        root = [36, 36, 41, 34][i % 4] if i != 11 else 36
        if i >= 2:
            for j in [0, 6, 10] if i % 2 == 0 else [0, 4, 12]:
                put("Kick", j, 36, 1, 103)
                put("Sub", j, root, 3, 91)
        put("Cello", 0, root + 12, 12 if i == 7 else 16, 66)
        if i in (1, 4, 6, 8, 10):
            for j, k in [
                (0, 60),
                (3, 60),
                (6, 67),
                (10, 65),
                (12, 63 if i < 8 else 67),
            ]:
                put("Trumpet", j, k, 2, 102 if j % 6 == 0 else 82)
        elif i in (5, 9, 11):
            for j, k in [(0, 67), (4, 65), (6, 63), (10, 60)]:
                put("Trumpet", j, k, 2, 98)
    validate(s)
    return s, direction


def render(s, audio):
    rng = np.random.default_rng(617)
    tracks = {}

    def frame(t):
        return musical(t, s["tempo"], RATE)

    for line in s["parts"]:
        key = line["id"]
        out = np.zeros(frame(48) + RATE)
        for n in line["notes"]:
            at = F(n["onset"])
            start = frame(at)
            dur = frame(at + F(n["duration"])) - start
            v = n["velocity"] / 110
            k = n["sounding"]
            length = (
                dur
                + {
                    "Trumpet": 7200,
                    "Cello": 4800,
                    "FrameProxy": 9600,
                    "Stick": 3000,
                    "Sub": 1000,
                    "Kick": 6000,
                }[key]
            )
            if at < 31:
                length = min(length, frame(31) - start)
            t = np.arange(length) / RATE
            x = 2 * np.pi * t
            if key == "FrameProxy":
                rim = k == 52
                sig = sum(
                    g * np.sin(x * f) * np.exp(-t * d * (2 if rim else 1))
                    for f, g, d in [
                        (136, 0.25 if rim else 1, 17),
                        (218, 0.56, 23),
                        (307, 0.7 if rim else 0.22, 34),
                        (492, 0.3 * v, 60),
                    ]
                )
                sig = 0.23 * (
                    sig + 0.22 * v * rng.normal(size=len(t)) * np.exp(-350 * t)
                )
            elif key == "Stick":
                sig = (
                    0.12
                    * (np.sin(x * 860) + 0.5 * rng.normal(size=len(t)))
                    * np.exp(-70 * t)
                )
            elif key == "Kick":
                sig = (
                    0.45
                    * np.sin(2 * np.pi * (55 * t + 2.7 * (1 - np.exp(-48 * t))))
                    * np.exp(-15 * t)
                )
            elif key == "Sub":
                ph = x * 440 * 2 ** ((k - 69) / 12)
                sig = (
                    0.28 * (np.sin(ph) + 0.28 * np.sin(2 * ph)) * (1 - np.exp(-27 * t))
                )
            else:
                mapping = (
                    {60: "C3", 65: "F3", 67: "G3"}
                    if key == "Trumpet"
                    else {50: "D2", 57: "A2"}
                )
                base = min(mapping, key=lambda n: abs(n - k))
                a = next(
                    v for name, v in audio.items() if "_" + mapping[base] + "_" in name
                )
                pos = t * 44100 * 2 ** ((k - base) / 12)
                assert pos[-1] < len(a)
                sig = np.interp(pos, np.arange(len(a)), a) * (
                    0.41 if key == "Trumpet" else 0.24
                )
            sig *= (
                v
                * np.minimum(1, t * 1500)
                * np.clip(
                    (length - 1 - np.arange(length)) / min(2000, length // 4), 0, 1
                )
            )
            out[start : start + length] += sig
        assert np.isfinite(out).all() and np.max(abs(out)) > 0.01
        tracks[key] = out
    return tracks


def main(folder):
    if not __debug__:
        raise RuntimeError("requires assertions")
    tool("ffmpeg")
    assets, audio = sources()
    s, direction = plan()
    mid, mreport = export_midi(s)
    xml, xreport = export_xml(s)
    import_midi(mid)
    import_xml(xml)
    t = time.perf_counter()
    tracks = render(s, audio)
    seconds = time.perf_counter() - t
    repeat = render(s, audio)
    assert all(np.array_equal(a, repeat[k]) for k, a in tracks.items())
    folder.mkdir(exist_ok=False)
    (folder / "Study.mid").write_bytes(mid)
    (folder / "Study.musicxml").write_bytes(xml)
    (folder / "Study.json").write_text(
        json.dumps(
            {"score": s, "direction": direction, "midi": mreport, "xml": xreport},
            indent=2,
        )
    )
    mix = sum(tracks.values())
    scale = 0.71 / np.max(abs(mix))
    gap = mix[620000:640000]
    assert len(gap) == 20000 and not np.any(gap) and not np.any(mix[-24000:])
    results = {}
    for key, pcm in {
        "Signal": mix,
        "Rhythm": tracks["FrameProxy"] + tracks["Stick"] + tracks["Kick"],
        "Orchestra": tracks["Trumpet"] + tracks["Cello"],
        **tracks,
    }.items():
        a = np.rint(32767 * scale * pcm)
        assert np.max(abs(a)) < 32767
        file = folder / (key + ".wav")
        with wave.open(str(file), "wb") as w:
            w.setparams((1, 2, RATE, len(a), "NONE", ""))
            w.writeframes(a.astype("<i2").tobytes())
        results[key] = {
            "file": hashlib.sha256(file.read_bytes()).hexdigest(),
            "peak": float(np.max(abs(a)) / 32768),
        }
    report = {
        "scope": "synthetic frame drum proxy, mono lab only",
        "python": platform.python_version(),
        "numpy": np.__version__,
        "platform": platform.platform(),
        "source": assets,
        "score": fingerprint(s),
        "noteCounts": {p["id"]: len(p["notes"]) for p in s["parts"]},
        "tempo": 144,
        "rate": RATE,
        "seed": 617,
        "frames": len(mix),
        "silenceFrames": [620000, 640000],
        "repeatEqual": True,
        "renderSeconds": round(seconds, 4),
        "trackArrayBytes": sum(a.nbytes for a in tracks.values()),
        "files": results,
        "meter": meter(folder / "Signal.wav"),
    }
    (folder / "Probe.json").write_text(json.dumps(report, indent=2) + "\n")
    print(report["meter"], seconds)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
