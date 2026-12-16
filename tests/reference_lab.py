"""Opt-in original CC0-asset reference print and exact restore."""

import json
import shutil
from pathlib import Path

from studio.audio_service import export, inventory, read_json, receipt, render
from studio.contracts import encode
from studio.ensemble import courtyard
from studio.inventory import sha
from studio.music_service import load, revise, save_music
from studio.render import compile_part, profile
from studio.score import edit, fingerprint
from studio.smf import export_midi
from studio.store import Project, owner
from studio.twin import Transport, initial


def twin_report(p, report):
    total = 0
    evidence = {}
    for pid, row in report["parts"].items():
        events = read_json(p, row["batch"])
        if not events:
            continue
        seed = initial(
            pid,
            fingerprint(row["binding"]),
            report["receipt"]["revision"],
            row["binding"]["patch"],
        )
        args = (events[0]["score"], events[0]["performance"], 48000)
        full = Transport(seed, *args)
        recovery = Transport(seed, *args)
        cut = len(events) // 2
        for i, b in enumerate(events):
            full.apply(b)
            if i == cut:
                recovery.paused = True
                before = fingerprint(recovery.state)
                recovery.apply(b)
                assert fingerprint(recovery.state) == before
                recovery.paused = False
                recovery.disconnect()
                assert not recovery.state["voices"]
                try:
                    gap = Transport(seed, *args)
                    gap.apply(b)
                except ValueError:
                    pass
                else:
                    raise AssertionError("gap not detected")
                recovery.restore(full.state)
            recovery.apply(b)
        assert not full.state["voices"] and full.state == recovery.state
        target = int(events[0]["actions"][0]["intended"]) + 1
        recovery.seek(seed, events, target)
        assert recovery.state["voices"]
        checkpoint = fingerprint(recovery.state)
        recovery.apply(events[-1])
        assert fingerprint(recovery.state) == checkpoint
        for b in events:
            recovery.apply(dict(b, epoch=1))
        assert dict(recovery.state, epoch=0) == full.state
        total += full.state["sequence"]
        evidence[pid] = {
            "actions": full.state["sequence"],
            "final": fingerprint(full.state),
            "seek": checkpoint,
        }
    assert total >= 500
    return {
        "applied": total,
        "records": evidence,
        "excluded": "Piano SMF has no applied sample telemetry",
        "live": "unverified",
    }


def save(folder, name, data):
    (folder / (name + ".json")).write_text(
        json.dumps(data, indent=2) + "\n", encoding="utf-8"
    )


def run(name):
    root = Path("renders") / name
    root.mkdir(parents=True)
    score = courtyard()
    with Project("sessions", name, owner(name), True) as p:
        saved = save_music(p, p.head, score)
    with Project("sessions", name, owner(name)) as p:
        assert load(p, saved) == score
        print("Printing original", flush=True)
        original = render(p, saved)
        r = receipt(p, original)
        baseline = inventory(p)
        print("Exporting", flush=True)
        first = export(p, original)
        shutil.copytree(first, root / "Original")
        midi, loss = export_midi(score)
        (root / "Original/score.mid").write_bytes(midi)
        save(root / "Original", "projection", loss)
        validation = twin_report(p, r)
        print("Printing revision", flush=True)
        change = revise(p, original, "Cello", 17, 24, "accent")
        revised = load(p, change)
        assert edit(score, "Cello", 17, 24, "accent") == revised
        count = 0
        for a, b in zip(score["parts"], revised["parts"], strict=True):
            if a["id"] != "Cello":
                assert a == b
            else:
                for n, m in zip(a["notes"], b["notes"], strict=True):
                    if 17 <= int(n["measure"][1:]) <= 24:
                        assert dict(n, technique="accent") == m and n != m
                        count += 1
                    else:
                        assert n == m
        after = render(p, change)
        second = export(p, after)
        rev = receipt(p, after)
        for pid, old in r["receipt"]["stems"].items():
            if pid in ("Cello", "Reference"):
                assert old != rev["receipt"]["stems"][pid]
            else:
                assert (
                    old == rev["receipt"]["stems"][pid]
                    and sha(second / (pid + ".wav")) == old
                )
                assert rev["parts"][pid]["reusedFrom"] == r["receipt"]["job"]
        alt = root / "Revised"
        alt.mkdir()
        for path in second.iterdir():
            if path.suffix != ".wav" or path.stem in ("Reference", "Cello"):
                shutil.copy2(path, alt / path.name)
        data, loss = export_midi(revised)
        (alt / "score.mid").write_bytes(data)
        save(alt, "projection", loss)
        print("Restoring", flush=True)
        restored = p.restore(after, original)
        assert (
            p.snapshot(restored) == p.snapshot(original) and load(p, restored) == score
        )
        inst = next(i for i in score["parts"] if i["instrument"] == "Synth")
        patches = [
            compile_part(
                score, inst, 48000, profile("Synth", b), r["receipt"]["backend"]
            )["binding"]
            for b in [False, True]
        ]
        assert (
            patches[0]["score"] == patches[1]["score"] == fingerprint(score)
            and patches[0]["patch"] != patches[1]["patch"]
        )
        ev = list(p.events())
        for job in (r["receipt"]["job"], rev["receipt"]["job"]):
            assert (
                sum(e["type"] == "job.done" and e["correlation"] == job for e in ev)
                == 1
            )
        save(root, "events", ev)
        save(root, "twin", validation)
        save(
            root,
            "comparison",
            {
                "saved": saved,
                "original": original,
                "revision": after,
                "restored": restored,
                "snapshot": fingerprint(p.snapshot(restored)),
                "changed": count,
                "unchangedStems": 7,
                "inventory": baseline,
                "bindings": patches,
                "scopeFrames": [1920000, 2880000],
                "events": fingerprint(ev),
            },
        )
        save(
            root,
            "files",
            {
                x.relative_to(root).as_posix(): {
                    "sha256": sha(x),
                    "bytes": x.stat().st_size,
                }
                for x in sorted(root.rglob("*"))
                if x.is_file()
            },
        )
        print(
            encode(
                {
                    "root": str(root),
                    "actions": validation["applied"],
                    "changes": count,
                    "originalPeak": r["mix"]["peak"],
                    "revisedPeak": rev["mix"]["peak"],
                }
            )
        )


if __name__ == "__main__":
    import sys

    run(sys.argv[1])
