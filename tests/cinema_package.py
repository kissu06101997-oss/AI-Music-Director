"""Recheck private projects, assemble editable print packages and blind pairs."""

import itertools
import json
import random
import shutil
import sys
from pathlib import Path

from studio.audio_service import read_json
from studio.cine_dsp import np, preflight
from studio.cine_mix import db, mono
from studio.cine_score import ports
from studio.cine_voices import registry
from studio.cinema import reopen
from studio.inventory import sha
from studio.notation import export_xml, import_xml
from studio.smf import export_midi, import_midi
from studio.store import Project, child, owner
from studio.timing import musical

from .cinema_lab import OUT, ROOT, receipt, write


def get(path):
    return json.loads(path.read_text(encoding="utf8"))


def copy(p, h, path):
    p.need("EXPORT_FILES")
    src = child(p.blobs, h)
    if not path.exists():
        shutil.copyfile(src, path)
    assert sha(path) == h


def project(name, index, mode):
    with Project(ROOT, name, owner(name)) as p:
        p.need("EXPORT_FILES")
        rev = index[mode]
        rec, s, plan, rows, events = reopen(p, rev)
        r = receipt(p, rev)
        f = OUT / name / mode
        f.mkdir(exist_ok=True)
        caps = registry()
        bindings = {k: caps[k] for k in r["rights"]}
        for c in bindings.values():
            preflight(c)
        write(f / "Bindings.json", bindings)
        write(f / "Session.json", rec)
        write(f / "Score.json", s)
        write(f / "Evaluation.json", r)
        write(f / "Ledger.json", list(p.events()))
        write(
            f / "Direction.json",
            {
                k: read_json(p, v)
                for k, v in rec["refs"].items()
                if not k.startswith("play")
            },
        )
        write(f / "Contacts.json", read_json(p, rec["contacts"]))
        applied = {k: read_json(p, v["applied"]) for k, v in r["stems"].items()}
        write(f / "Applied.json", applied)
        for k, v in applied.items():
            assert [(x["note"], x["appliedFrame"]) for x in v] == [
                (e["note"], e["start"]) for e in events[k]
            ]
            assert all(x["releaseFrame"] < r["graph"]["frames"] for x in v)
        reports = {
            "additionalLoss": "Maintain separate MIDI destinations. Score, contact, zone, expiry, returns, pan, microtiming and room data require session sidecars."
        }
        for j, port in enumerate(ports(s)):
            data, ex = export_midi(port)
            reports["Port" + str(j + 1)] = [ex, import_midi(data)[1]]
            (f / f"Port{j + 1}.mid").write_bytes(data)
        data, ex = export_xml(s)
        reports["Staff"] = [ex, import_xml(data)[1]]
        (f / "Staff.musicxml").write_bytes(data)
        write(f / "Projection.json", reports)
        copy(p, r["master"], f / "Master.wav")
        if mode == "original" and not name.endswith("B"):
            dest = OUT / "Listen"
            dest.mkdir(exist_ok=True)
            copy(p, r["master"], dest / (name + "-" + index["genre"] + ".wav"))
        graph = r["graph"]
        copy(p, graph["reference"], f / "Reference.wav")
        for k, h in graph["buses"].items():
            copy(p, h, f / ("Bus-" + k + ".wav"))
        starts = [musical(4 * i, s["tempo"]) for i in range(plan["bars"] + 1)]
        stats = {}
        for row in rows:
            k = row["seat"]
            path = f / (k + "-" + row["instrument"] + ".wav")
            copy(p, r["stems"][k]["audio"], path)
            x = mono(path, graph["frames"])
            stats[k] = {
                "transients": len(events[k]),
                "instrument": row["instrument"],
                "barPeaksDB": [
                    db(np.max(abs(x[a:b]))) for a, b in itertools.pairwise(starts)
                ],
                "techniques": sorted({e["gesture"] for e in events[k]}),
            }

        def active(first, last):
            return [
                k
                for k, v in stats.items()
                if max(v["barPeaksDB"][first - 1 : last]) > -60
            ]

        density = [
            sum(a <= e["plannedFrame"] < b for line in events.values() for e in line)
            for a, b in itertools.pairwise(starts)
        ]
        issues = sorted({c["limit"] for c in bindings.values()})
        issues += [
            "Human review pending. No release, equivalence or authenticity claim.",
            "Projections cannot replace the full project. All pitches at concert pitch.",
        ]
        info = {
            "schema": "cinematicAnalysis/1.0",
            "stats": stats,
            "onsets": density,
            "active": active(1, len(density)),
            "tempo": s["tempo"],
            "tala": s.get("tala"),
            "sections": plan["sections"],
            "limitations": issues,
        }
        if name == "T01":
            info.update(
                densityRatio=(sum(density[28:31]) / 12) / (sum(density[24:28]) / 16),
                entering=sorted(set(active(33, 40)) - set(active(1, 8))),
            )
            assert info["densityRatio"] >= 1.25 and len(info["entering"]) >= 2
            gap = r["pauses"][0]
            assert (
                gap["start"] == 2540000
                and gap["end"] == 2560000
                and gap["peakDB"] < -70
                and gap["arrivalMS"] <= 10
            )
        write(f / "Analysis.json", info)
        files = {
            path.name: sha(path)
            for path in sorted(f.iterdir())
            if path.is_file() and path.name != "Files.json"
        }
        write(f / "Files.json", files)
        q = r["qc"]
        return {
            "master": r["master"],
            "score": r["score"],
            "files": sha(f / "Files.json"),
            "receipt": files["Evaluation.json"],
            "ports": len(reports) - 2,
            "frames": r["end"],
            "active": len(info["active"]),
            "contacts": sum(density),
            "LUFS": q["integratedLUFS"],
            "dBTP": q["truePeakDBTP"],
            "pause": r["pauses"],
            "null": graph["residualPeakDB"],
            "correlation": graph["correlation"],
            "bands": graph["bandShares"],
            "crest": graph["crestDB"],
            "seconds": r["wall"],
            "cpu": r["cpu"],
            "sourceCheck": r["load"],
            "frozen": sum(x["reused"] for x in r["stems"].values()),
            "densityRatio": info.get("densityRatio"),
            "entering": info.get("entering"),
        }


def assemble(name):
    folder = OUT / name
    index = get(folder / "index.json")
    if name.endswith("B"):
        result = project(name, index, "original")
    else:
        result = {
            "genre": index["genre"],
            "edit": index["change"],
            "original": project(name, index, "original"),
            "revised": project(name, index, "revised"),
        }
    write(folder / "checks.json", result)
    print(name, "packaged", flush=True)


def blind():
    group = OUT / "Blind"
    group.mkdir(exist_ok=True)
    key = {}
    summary = {}
    rng = random.Random(68521)
    order = [f"T{i:02}" for i in range(1, 16)]
    order += rng.sample(order, 3)
    rng.shuffle(order)
    for i, k in enumerate(order):
        base = get(OUT / k / "checks.json")
        alt = get(OUT / (k + "B") / "checks.json")
        assert (
            base["original"]["master"] != alt["master"]
            and abs(base["original"]["LUFS"] - alt["LUFS"]) <= 0.2001
        )
        summary[k] = dict(base, alternate=alt)
        pair = [k, k + "B"]
        rng.shuffle(pair)
        for label, name in zip("AB", pair, strict=True):
            file = f"Pair{i + 1:02}{label}.wav"
            dst = group / file
            src = OUT / name / "original" / "Master.wav"
            if not dst.exists():
                shutil.copyfile(src, dst)
            assert sha(dst) == sha(src)
            key[file] = {"project": name, "sha": sha(dst)}
    write(OUT / "PrivateKey.json", key)
    write(
        Path("docs/validation/PHASE_6B_PRODUCTIONS.json"),
        {
            "scope": "Local offline stereo drafts only. No human decisions.",
            "cues": dict(sorted(summary.items())),
        },
    )


if __name__ == "__main__":
    for name in sys.argv[1:]:
        if name == "blind":
            blind()
        else:
            assemble(name)
