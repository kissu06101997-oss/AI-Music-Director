"""Check the published Phase 6 ledger, optionally reading private workstation media."""

import hashlib
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent


def load(name):
    return json.loads((HERE / (name + ".json")).read_text(encoding="utf8"))


def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def verify(folder, inventory, digest, size):
    path = folder / inventory
    assert sha(path) == digest
    files = json.loads(path.read_text(encoding="utf8"))
    assert len(files) == size
    for name, expected in files.items():
        source = (folder / name).resolve()
        assert source.is_relative_to(folder.resolve()) and sha(source) == expected


def main(private):
    if not __debug__:
        raise RuntimeError("verification requires assertions enabled")
    r = load("PHASE_6_ACCEPTANCE")
    files = load("PHASE_6_FILES")
    assert len(files) == 119
    cue = r["productions"]["LanternRiver"]
    assert len(r["productions"]) == 4
    for name, entry in r["productions"].items():
        roles = entry["roles"]
        assert len({a["role"] for a in roles}) == 21
        assert sum(bool(a["results"]) for a in roles) == 14
        for row in roles:
            assert bool(row["results"]) != bool(row["skip"]) and row["reviewer"]
            assert all(job["input"] and job["output"] for job in row["results"])
        for version in ("original", "revised") if "revised" in entry else ("original",):
            take = entry[version]
            q = take["qc"]
            assert q["rights"] and q["provenance"] and q["complete"]
            assert q["frames"] == take["programFrames"] + take["tail"] == q["expected"]
            assert not (q["origin"] or q["dropouts"] or q["invalid"])
            assert q["residualPeakDB"] < -90 and abs(q["integratedLUFS"] + 23) <= 0.5
            assert q["truePeakDBTP"] <= -1 and not take["report"]["humanAcceptance"]
            assert files[f"{name}/{version.title()}/Master.wav"] == take["master"]
    a, b = cue["original"], cue["revised"]
    assert len(a["parts"]) == 8 and a["programFrames"] == 5760000
    assert a["console"]["maxReduction"] > 0 and a["master"] != b["master"]
    assert r["isolation"]["master"] == a["master"]
    assert r["isolation"]["review"]["retained"] == ["rejected", "approved"]
    for kind in ("parts", "stems"):
        assert set(a[kind]) == set(b[kind])
        assert {k for k in a["parts"] if a[kind][k] != b[kind][k]} == {"Cello"}
    assert load("PHASE_6_COMPARISON")["regions"]["Cello"]["unchangedNotesOutside"]
    assert len(load("R03")["cases"]) == 20
    s = load("R07")
    assert len(s["cases"]) == 100 and s["passes"] == 2 and s["exhaustion"]["errors"]
    assert not (s["stuck"] or s["lostEndpoints"] or s["bendLeaks"])
    audit = load("R04")
    assert (
        audit["hits"] == 10 and audit["falseFlags"] <= 2 and len(audit["trials"]) == 30
    )
    faults = load("R12_PHASE6")
    assert Counter(i["expected"] for i in faults["results"]) == dict.fromkeys(
        ("clip", "silence", "offset", "polarity"), 3
    )
    for i in faults["results"]:
        assert i["first"]["kind"] == i["expected"]
        assert (
            abs(i["first"]["startFrame"] - i["plantedFrame"]) <= faults["windowFrames"]
        )
    panels = load("PHASE_6_PANEL")
    assert panels["source"] == r["manifest"] and not panels["reviewed"]
    assert list(panels["playerExcerpts"].values()) == [10] * 3
    assert len(panels["engineers"]) == 2
    for e in panels["engineers"]:
        assert e["maxDeltaLU"] <= 0.2 and e["repeats"] * 5 == e["pairs"]
    vectors = load("R19_METERS")["cases"]
    assert len(vectors) == 10 and all(v["passed"] for v in vectors)
    export = load("R19_EXPORTS")
    assert export["staleRejected"] and export["approvedPositiveControl"]
    assert export["deniedFiles"] == 0 and len(set(r["hardStops"])) == 14
    assert export["blockedQCExports"] == r["hardStops"]
    assert len(load("PHASE_6_REGRESSION")["passed"]) == 69
    ci = load("PHASE_6_CI")
    assert ci["head"] == "394c9ef73b3d3a815a660f088691d12405365ebc"
    assert ci["status"] == "success" and len(ci["jobs"]) == 6
    assert {job["name"] for job in ci["jobs"] if job["conclusion"] == "success"} == {
        f"quality ({os}-latest, {version})"
        for os in ("ubuntu", "macos", "windows")
        for version in ("3.12", "3.14")
    }
    if private:
        verify(ROOT / "renders/Director", "Manifest.json", r["manifest"], 119)
        verify(ROOT / "renders/Review6", "Inventory.json", panels["inventory"], 50)
        assert load("PHASE_6_FILES") == json.loads(
            (ROOT / "renders/Director/Manifest.json").read_text(encoding="utf8")
        )
        print("PASS 119 local production files and 50 panel clips")
    print("PASS Phase 6 public evidence checks")
    print("OPEN human review R06/R12, Q1-Q8 and release")


if __name__ == "__main__":
    main("--private" in sys.argv)
