"""Compile rational Score IR directly to fixed-size native blocks."""

import shutil
import struct
import wave
from datetime import UTC, datetime
from fractions import Fraction as F
from pathlib import Path

from .build_audio import binary
from .contracts import make
from .inventory import bind_audio, relink, sha
from .performance import bend, spans
from .score import ensure, fingerprint, measures
from .timing import musical, ticks
from .workers import BANK, piano, run_worker

# model, low, high, gain, equal-power pan, articulations and controls
PROFILES = {
    "Piano": (0, 21, 108, 1.2, -0.14, ["normal"], ["cc64", "cc11", "bend"]),
    "Violin": (1, 55, 71, 1.65, -0.38, ["normal", "tenuto"], ["cc11", "bend"]),
    "Cello": (1, 44, 63, 0.64, 0.29, ["normal", "accent", "tenuto"], ["cc11", "bend"]),
    "Bass": (1, 28, 44, 0.65, 0, ["normal", "staccato"], ["cc11"]),
    "Percussion": (1, 67, 83, 0.54, 0.4, ["normal"], ["cc11"]),
    "Synth": (
        2,
        36,
        84,
        0.045,
        -0.21,
        ["normal", "tenuto", "staccato", "accent"],
        ["cc11", "cc1", "bend"],
    ),
    "Tabla": (3, 48, 72, 0.053, -0.27, ["stroke"], ["cc11", "cc1"]),
    "Veena": (4, 43, 83, 0.047, 0.34, ["normal", "gamaka", "meend"], ["cc11", "bend"]),
}
ACTIONS = {
    "accent": 1,
    "Dha": 2,
    "Dhin": 3,
    "Na": 4,
    "Tin": 5,
    "Tun": 6,
    "Ta": 7,
    "Te": 8,
    "Ge": 9,
    "Ke": 10,
}
CONTROLS = {"bend": 0, "cc11": 1, "cc1": 2}


def profile(instrument, bright=False):
    model, lo, hi, gain, pan, tech, cc = PROFILES[instrument]
    ensure(not bright or model in (2, 4), "unknown preset")
    if model == 0:
        deps = {**BANK["fluid"], "bank": BANK["sf2"]}
    else:
        deps = {
            Path(z["source"]).name: z["sha256"]
            for z in BANK["zones"].get(instrument, [])
        }
    settings = {
        "model": model,
        "gain": gain,
        "pan": pan,
        "color": 2 if bright else 1,
        "seed": 1,
    }
    triggers = {
        k: {
            "trigger": {
                "accent": "forte + attack",
                "staccato": "short gate",
                "stroke": "Dha/Dhin/Na/Tin/Tun/Ta/Te/Ge/Ke",
                "gamaka": "bridge bend",
                "meend": "bridge bend",
            }.get(k, "sustain" if k == "tenuto" else instrument),
            "lead": 0,
            "exclusive": "voice",
            "release": "natural or envelope",
            "reset": "note",
        }
        for k in tech
    }
    return make(
        "patchMap",
        id=instrument + (".bright" if bright else ".main"),
        dependencies=deps,
        preset=fingerprint(settings),
        state=fingerprint([settings, deps, BANK["zones"].get(instrument, [])]),
        bank=-1 if model else 0,
        program=-1 if model else 0,
        low=lo,
        high=hi,
        voices=15 if not model else 64,
        actions=triggers,
        layers=[{"low": 1, "high": 127, "sequence": "fixed"}],
        cc={
            k: {
                "cc1": "bayan pressure" if model == 3 else "cutoff",
                "cc11": "expression",
                "cc64": "sustain",
                "bend": "pitch",
            }[k]
            for k in cc
        },
        bend=200 if "bend" in cc else 0,
        precision=14 if "bend" in cc else 7,
        scope="note" if model else "channel",
        tuning="A440",
        parameters={
            "gain": {
                "units": "milli",
                "minimum": 0,
                "maximum": 4000,
                "default": round(gain * 1000),
                "granularity": "print",
            }
        },
    )


def rights_for(instrument):
    sample = (
        "FreePats KW CC0"
        if instrument == "Piano"
        else "VSCO CE CC0"
        if instrument in BANK["zones"]
        else "no samples"
    )
    return {
        "samples": sample,
        "instrument": "external FluidSynth local use"
        if instrument == "Piano"
        else "studio native local use",
        "state": "original",
        "preset": "original",
        "visuals": "unknown-disabled",
        "use": "owner-authorized local print and stem review",
    }


def compile_part(score, part, rate, patch, backend):
    ensure(
        rate in (44100, 48000) and F(score["tuning"]) == 440,
        "unsupported tuning or rate",
    )
    instrument = part["instrument"]
    ensure(
        patch
        in [profile(instrument)]
        + ([profile(instrument, True)] if instrument in ("Synth", "Veena") else []),
        "missing approved patch",
    )
    binding = bind_audio(score, part, patch, backend, rights_for(instrument))
    model, _, _, gain, pan, _, _ = PROFILES[instrument]
    end = list(measures(score))[-1][2]

    def frame(t):
        return musical(t, score["tempo"], rate)

    length = frame(end)
    ensure(0 < length <= 600 * rate, "print exceeds ten minutes")
    zones = BANK["zones"].get(instrument, [])
    voices = []
    boundaries = []
    error = 0
    for note, stop in spans(part):
        start = F(note["onset"])
        gate = start + (stop - start) / 2 if note["technique"] == "staccato" else stop
        on, off = frame(start), frame(gate)
        ensure(off > on and note["velocity"] > 0, "zero-length or silent note")
        error = max(
            error, *[abs(frame(t) - frame(F(ticks(t), 960))) for t in (start, stop)]
        )
        midi = note["sounding"]
        match = note["bol"] if model == 3 else note["technique"]
        ensure(
            (
                model == 3
                and match in ("Dha", "Dhin", "Tin", "Na", "Tun", "Ta", "Te", "Ge", "Ke")
            )
            or (model != 3 and not note["bol"]),
            "invalid stroke",
        )
        action = ACTIONS.get(match, 0)
        index = 0
        root = midi
        if zones:
            candidates = [
                i for i, z in enumerate(zones) if z["accent"] == (action == 1)
            ]
            index = min(candidates, key=lambda i: abs(zones[i]["root"] - midi))
            root = zones[index]["root"]
        pts = []
        ensure(not note["cents"] or patch["bend"], "microtonal patch unavailable")
        bend(note["cents"])
        for point in note["points"]:
            k = point["control"]
            t = start + F(point["at"])
            if k == "bend":
                bend(note["cents"], point["value"])
            if model:
                ensure(t <= gate, "point after gate")
                pts.append([frame(t) - on, CONTROLS[k], point["value"]])
        ensure(len({(pt[0], pt[1]) for pt in pts}) == len(pts), "control collapse")
        voices.append(
            {
                "note": note["id"],
                "technique": match,
                "fields": [
                    on,
                    off,
                    midi,
                    note["velocity"],
                    action,
                    index,
                    root,
                    note["cents"]
                    + (zones[index].get("correctionCents", 0) if zones else 0),
                ],
                "points": pts,
            }
        )
        boundaries.extend([(on, 1), (off + 2 * rate, -1)])
    ensure(voices and len(voices) <= 100000, "empty or oversized stem")
    active = 0
    for _, inc in sorted(boundaries):
        active += inc
        ensure(not model or active <= patch["voices"], "native voice exhaustion")
    return {
        "binding": binding,
        "patch": patch,
        "rights": rights_for(instrument),
        "end": length,
        "frames": length + rate * 4,
        "rate": rate,
        "voices": voices,
        "model": model,
        "gain": gain,
        "pan": pan,
        "color": 2 if patch["id"].endswith(".bright") else 1,
        "drone": score["drone"],
        "zones": zones,
        "maxSMFTickError": error,
    }


def graph_delays(graph):
    # Ordered DAG. Reject forward references and feedback.
    totals: dict = {}
    inserts = {}
    for node, (latency, parents) in graph.items():
        ensure(latency >= 0 and all(p in totals for p in parents), "invalid graph")
        longest = max((totals[p] for p in parents), default=0)
        inserts[node] = {p: longest - totals[p] for p in parents}
        totals[node] = longest + latency
    return totals, inserts


def execute(p, build, stage, plan, job, cancel, inputs=()):
    rate, frames = plan["rate"], plan["frames"]
    fields = [
        1,
        rate,
        frames,
        plan["model"],
        plan["gain"],
        plan["pan"],
        440,
        plan["drone"],
        plan["color"],
        len(plan["zones"]),
        len(plan["voices"]) if plan["model"] else 0,
    ]
    fields.extend(plan.get("depths", []))
    if plan["model"]:
        for v in plan["voices"]:
            fields.extend(v["fields"] + [len(v["points"])])
            for pt in v["points"]:
                fields.extend(pt)
    if inputs:
        fields.append(len(inputs))
        for i, (path, latency) in enumerate(inputs):
            ensure(path.stat().st_size == 8 * (frames + latency), "unaligned input")
            (stage / f"in{i}").hardlink_to(path)
            fields.append(latency)
    (stage / "plan").write_text(" ".join(map(str, fields)))
    exe, buildinfo = binary(build)
    ms = run_worker(p, exe, buildinfo["binary"], [], stage, job, cancel)
    output = stage / "audio.raw"
    ensure(output.stat().st_size == 8 * frames, "incomplete worker output")
    peak, rms, drain, p99, maximum, ram, read, cpu = map(
        float, (stage / "stats").read_text().split()
    )
    ensure(
        peak < 1 and rms > 0 and drain < 0.00003163,
        "silence, clipping or unresolved tail",
    )
    return {
        "pcm": sha(output),
        "frames": frames,
        "rate": rate,
        "peak": peak,
        "rms": rms,
        "last2sPeak": drain,
        "blockP99ms": p99,
        "blockMaxMs": maximum,
        "peakKiB": ram,
        "readBytes": read,
        "cpuMs": cpu,
        "wallMs": ms,
        "realTimeFactor": ms * rate / (1000 * frames),
        "worker": buildinfo,
        "plan": sha(stage / "plan"),
    }


def print_part(p, build, lab, stage, s, part, plan, job, cancel):
    stage.mkdir()
    extra = {}
    if plan["model"] == 0:
        extra = piano(p, lab, dict(s, parts=[part]), stage, plan["rate"], job, cancel)
    depths = []
    for i, z in enumerate(plan["zones"]):
        path = relink(child_root(lab), Path(z["source"]).name, z["sha256"])
        with wave.open(str(path)) as w:
            (stage / f"zone{i}").write_bytes(w.readframes(w.getnframes()))
            depths.append(w.getsampwidth())
    qc = execute(p, build, stage, dict(plan, depths=depths), job, cancel)
    if extra:
        qc["external"] = extra
    return qc


def child_root(lab):
    from .store import child

    return child(lab, "chamber")


def sum_plan(rate, frames):
    return {
        "rate": rate,
        "frames": frames,
        "model": 5,
        "voices": [],
        "zones": [],
        "drone": 0,
        "color": 1,
        "gain": 1,
        "pan": 0,
    }


def acknowledgements(stage, plan, score, job, event):
    # The external SMF backend has no applied sample log.
    if not plan["model"]:
        return []
    actual = [
        tuple(map(int, line.split()))
        for line in (stage / "ack").read_text().splitlines()
    ]
    intended = []
    for i, v in enumerate(plan["voices"]):
        a, b = v["fields"][:2]
        intended.extend([(a, i, -1), (b, i, -2)])
        intended.extend((a + pt[0], i, j) for j, pt in enumerate(v["points"]))
    ensure(sorted(actual) == sorted(intended), "unacknowledged actions")
    blocks: dict = {}
    for ordinal, (f, i, j) in enumerate(
        sorted(actual, key=lambda item: (item[0], item[1], item[2] == -2, item[2]))
    ):
        voice = plan["voices"][i]
        if j < 0:
            kind, value = ("on", voice["fields"][3]) if j == -1 else ("off", 0)
        else:
            _, k, value = voice["points"][j]
            kind = ["bend", "cc11", "cc1"][k]
        origin = f // 256 * 256
        blocks.setdefault(origin, []).append(
            {
                "offset": f - origin,
                "ordinal": ordinal,
                "note": voice["note"],
                "voice": i,
                "kind": kind,
                "value": value,
                "technique": voice["technique"],
                "intended": str(f),
                "outcome": "applied",
            }
        )
    performance = fingerprint(plan["voices"])
    return [
        make(
            "performanceBatch",
            score=score,
            performance=performance,
            instance=plan["binding"]["part"],
            rate=plan["rate"],
            epoch=0,
            frame=str(start),
            job=job,
            event=event,
            actions=actions,
        )
        for start, actions in blocks.items()
    ]


def broadcast(raw, destination, rate, reference):
    """EBU bext v1 / IEEE stereo float, common time reference zero."""
    now = datetime.now(UTC)
    body = struct.pack(
        "<256s32s32s10s8sQH64s190s",
        b"AI Music Director stereo reference",
        b"Studio",
        reference.encode("ascii")[:32],
        now.strftime("%Y-%m-%d").encode(),
        now.strftime("%H:%M:%S").encode(),
        0,
        1,
        b"",
        b"",
    )
    fmt = struct.pack("<HHIIHHH", 3, 2, rate, 8 * rate, 8, 32, 0)
    size = raw.stat().st_size
    header = b""
    for label, data in [
        (b"bext", body),
        (b"fmt ", fmt),
        (b"fact", struct.pack("<I", size // 8)),
    ]:
        header += struct.pack("<4sI", label, len(data)) + data
    with destination.open("xb") as dst, raw.open("rb") as src:
        dst.write(
            struct.pack("<4sI4s", b"RIFF", size + len(header) + 12, b"WAVE")
            + header
            + struct.pack("<4sI", b"data", size)
        )
        shutil.copyfileobj(src, dst)
    return sha(destination)
