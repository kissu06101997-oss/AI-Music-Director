"""Opt-in private reference productions. Run in fresh sessions or verify existing renders."""

import json
import os
import shutil
import subprocess
import sys
from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory

from studio.audio_service import read_json, receipt, render
from studio.commission import commission, feedback
from studio.direction_cli import host
from studio.director import ROLES, document
from studio.inventory import sha
from studio.listening import compare
from studio.mastering import measure_delivery, tool
from studio.notation import export_xml, import_xml
from studio.production import (
    annotate,
    candidate,
    export_candidate,
    produce,
    review_scope,
)
from studio.score import fingerprint
from studio.smf import export_midi, import_midi
from studio.store import Project, child, owner

from .reference_lab import twin_report
from .test_mastering import corruptions

BRIEFS = json.loads(Path(__file__).with_name("phase6_briefs.json").read_text())
MAIN = "LanternRiver"
CHANGE = {
    "pid": "Cello",
    "first": 17,
    "last": 24,
    "technique": "normal",
    "velocity": 49,
}


def save(path, x):
    with path.open("x", encoding="utf-8") as f:
        json.dump(x, f, indent=2, allow_nan=False)
        f.write("\n")


def create(root, name):
    choice, brief = BRIEFS[name]
    with Project(root, name, owner(name), True) as p:
        proposal = host(
            p,
            p.head,
            "propose",
            {"schema": "direction/1.0", "operation": "brief", "data": brief},
        )
        score = commission(p, proposal, "realize", choice, draft=True)
        produce(p, render(p, score), "mix1")
    if name == MAIN:
        with Project(root, name, owner(name)) as p:
            original = p.head
            graph = candidate(p, original)["blend"]["graph"]
            replay = produce(p, p.head, "repeat", graph)
            edit = feedback(p, replay, "soften", CHANGE)
            revised = produce(p, render(p, edit), "newmix", graph)
            p.restore(revised, original)


def private_copy(p, h, path):
    src = child(p.blobs, h)
    with src.open("rb") as f, path.open("xb") as g:
        shutil.copyfileobj(f, g)
    assert sha(path) == h


def package(p, rev, folder, listen, label):
    folder.mkdir()
    m = receipt(p, rev)
    review = candidate(p, rev)
    state = p.snapshot(rev)["artifacts"]
    direction = {
        k: read_json(p, h) for k, h in state.items() if k.startswith("direction.")
    }
    s = direction["direction.score"]
    notes = sum(len(t["notes"]) for t in s["parts"])
    assert fingerprint(s) == m["score"] and direction["direction.brief"][
        "source"
    ] == fingerprint(BRIEFS[p.name][1]["request"])
    save(folder / "Direction.json", direction)
    save(folder / "Score.json", s)
    save(folder / "Bindings.json", read_json(p, m["provenance"]["plans"]))
    save(folder / "Mix.json", review)
    save(folder / "Dry.json", m)
    midi, mr = export_midi(s)
    xml, xr = export_xml(s)
    import_midi(midi)
    import_xml(xml)
    (folder / "Score.mid").write_bytes(midi)
    (folder / "Score.musicxml").write_bytes(xml)
    save(folder / "Projection.json", {"MIDI": mr, "MusicXML": xr})
    for name, h in m["receipt"]["stems"].items():
        private_copy(p, h, folder / (name + ".wav"))
    save(
        folder / "Applied.json",
        {k: read_json(p, v["batch"]) for k, v in m["parts"].items()},
    )
    for bus, h in review["blend"]["files"].items():
        private_copy(p, h, folder / (bus + ".wav"))
    private_copy(p, review["finish"]["master"], folder / "Master.wav")
    shutil.copyfile(folder / "Master.wav", listen / (label + ".wav"))
    qc = review["finish"]["qc"]
    actual = measure_delivery(folder / "Master.wav")
    assert all(qc[k] == v for k, v in actual.items())
    if p.name == MAIN:
        subprocess.run(
            [
                tool("ffmpeg"),
                "-v",
                "error",
                "-nostdin",
                "-n",
                "-i",
                folder / "Cello.wav",
                "-ss",
                "40",
                "-t",
                "20",
                "-af",
                "volume=3,aresample=osf=s16:dither_method=triangular",
                "-c:a",
                "pcm_s16le",
                listen / (label + "-Cello.wav"),
            ],
            check=True,
        )
        assert int(m["receipt"]["end"]) == 5760000
    return {
        "revision": rev,
        "notes": notes,
        "source": m["score"],
        "parts": {v["id"]: fingerprint(v) for v in s["parts"]},
        "stems": m["receipt"]["stems"],
        "programFrames": int(m["receipt"]["end"]),
        "tail": int(m["receipt"]["tail"]),
        "master": review["finish"]["master"],
        "console": review["blend"]["console"],
        "qc": qc,
        "report": review["assess"],
        "actions": sum(row["actions"] for row in m["parts"].values()),
        "midi": sha(folder / "Score.mid"),
        "xml": sha(folder / "Score.musicxml"),
    }


def approval_fixture(p, old, new):
    # A disposable index exercises synthetic reviewer decisions. Never alter the real session.
    with (
        TemporaryDirectory(dir=p.path) as tmp,
        Project(
            tmp, p.name, replace(owner(p.name), actor="fixture-only"), True
        ) as test,
    ):
        p.db.backup(test.db)
        for f in p.blobs.iterdir():
            if f.is_file():
                os.link(f, test.blobs / f.name)
        a = test.restore(test.head, old)
        test.approve(a, review_scope(test, a), "rejected")
        b = test.restore(a, new)
        try:
            test.approve(a, review_scope(test, a))
        except ValueError:
            pass
        else:
            raise AssertionError("stale consent")
        try:
            export_candidate(test, b)
        except PermissionError:
            assert not (test.path / "exports").exists()
        else:
            raise AssertionError("no current consent")
        annotate(
            test,
            b,
            {
                "role": "owner",
                "firstFrame": 1920000,
                "lastFrame": 2880000,
                "issue": "balance",
                "rating": 3,
            },
        )
        test.approve(b, review_scope(test, b))
        # Inject a damaged QC record after authorization, before publication.
        from unittest.mock import patch

        ref = test.snapshot(b)["artifacts"]["master.finish"]
        good = read_json(test, ref)["qc"]

        def probe(broken):
            def changed(project, digest):
                data = read_json(project, digest)
                return dict(data, qc=broken) if digest == ref else data

            with patch("studio.production.read_json", changed):
                try:
                    export_candidate(test, b)
                finally:
                    assert not (test.path / "exports").exists()

        rejected = corruptions(good, probe)
        assert len(rejected) == 14
        assert (
            sha(Path(export_candidate(test, b)) / "Master.wav")
            == candidate(test, b)["finish"]["master"]
        )
        decisions = [
            e["payload"]["decision"] for e in test.events(kind="approval.recorded")
        ]
        assert decisions == ["rejected", "approved"]
        return {
            "scope": "synthetic decisions in copy only",
            "staleRejected": True,
            "deniedFiles": 0,
            "blockedQCExports": rejected,
            "retained": decisions,
        }


def isolation(p, revs, base):
    old, replay, new = revs
    before = candidate(p, old)
    assert candidate(p, replay)["finish"]["master"] == before["finish"]["master"]
    assert (
        candidate(p, replay)["blend"]["console"]["pcm"]
        == before["blend"]["console"]["pcm"]
    )
    assert p.snapshot(old) == p.snapshot(p.head)
    after = candidate(p, new)
    changes = compare(before["analysis"], after["analysis"])
    assert (
        changes["changed"] == ["Cello"]
        and before["finish"]["master"] != after["finish"]["master"]
    )
    count = 0
    for a, b in zip(
        document(p, old, "score")["parts"],
        document(p, new, "score")["parts"],
        strict=True,
    ):
        if a["id"] != "Cello":
            assert a == b
        else:
            for x, y in zip(a["notes"], b["notes"], strict=True):
                if x != y:
                    count += 1
                    assert (
                        17 <= int(x["measure"][1:]) <= 24
                        and dict(x, velocity=49, technique="normal", dynamic="p") == y
                    )
    assert count > 0
    a, b = [
        (base / name / "Cello.wav").read_bytes()[-5952000 * 8 :]
        for name in ("Original", "Revised")
    ]
    assert (
        a != b
        and a[: 1920000 * 8] == b[: 1920000 * 8]
        and a[2976000 * 8 :] == b[2976000 * 8 :]
    )
    return {
        "change": CHANGE,
        "changed": count,
        "unchanged": 7,
        "replay": replay,
        "restored": p.head,
        "master": before["finish"]["master"],
        "comparison": changes,
        "verifiedOutsideFrames": [1920000, 2976000],
        "review": approval_fixture(p, old, new),
    }


def run(root, out, generate=False):
    out.mkdir(parents=True, exist_ok=False)
    listen = out / "Listen"
    listen.mkdir()
    report = {
        "scope": "local offline drafts, no panel approval",
        "productions": {},
        "hardStops": corruptions(),
    }
    for name in BRIEFS:
        if generate:
            create(root, name)
        with Project(root, name, owner(name)) as p:
            p.need("EXPORT_FILES")
            base = out / name
            base.mkdir()
            events = list(p.events())
            save(base / "Events.json", events)
            save(base / "History.json", p.history())
            revs = [e["revision"] for e in events if e["type"] == "mix.evaluated"]
            tasks = [e["payload"] for e in events if e["type"] == "direction.completed"]
            roles = document(p, p.head, "assign")
            for role in roles:
                role["results"] = [x for x in tasks if x["role"] == role["role"]]
                assert bool(role["results"]) != bool(role["skip"])
            assert [r["role"] for r in roles] == list(ROLES)
            report["productions"][name] = {
                "validation": p.validate(),
                "roles": roles,
                "original": package(p, revs[0], base / "Original", listen, name),
            }
            if name == MAIN:
                report["productions"][name]["revised"] = package(
                    p, revs[-1], base / "Revised", listen, name + "-Revised"
                )
                report["isolation"] = isolation(p, revs, base)
                report["twin"] = twin_report(p, receipt(p))
            print(name, "verified", flush=True)
    files = {
        f.relative_to(out).as_posix(): sha(f)
        for f in sorted(out.rglob("*"))
        if f.is_file()
    }
    save(out / "Manifest.json", files)
    report["manifest"] = sha(out / "Manifest.json")
    save(out / "Qualification.json", report)


if __name__ == "__main__":
    run(Path("sessions"), Path("renders/Phase6"), "--generate" in sys.argv)
