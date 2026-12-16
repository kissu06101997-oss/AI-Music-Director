"""Verify every packaged file and derive arrangement measurements from played notes."""

from collections import Counter
from pathlib import Path

from studio.cine_plan import PROFILES
from studio.inventory import sha
from studio.mastering import gate
from studio.score import fingerprint

from .cinema_lab import OUT, write
from .cinema_package import get

SECONDS = [80, 60, 90, 90, 75, 75, 60, 60, 90, 75, 75, 75, 90, 90, 120]


def check():
    folder = Path("docs/validation")
    manifest = get(folder / "PHASE_6B_PRODUCTIONS.json")["cues"]
    assert len(manifest) == 15
    count = 0
    results = {}
    for i, (key, versions) in enumerate(sorted(manifest.items())):
        root = OUT / key
        genre = versions["genre"]
        minimum = PROFILES[genre][3]
        assert (
            sha(OUT / "Listen" / (key + "-" + genre + ".wav"))
            == versions["original"]["master"]
        )
        proof = {}
        for kind in ("original", "revised", "alternate"):
            v = versions[kind]
            f = (OUT / (key + "B") / "original") if kind == "alternate" else root / kind
            assert sha(f / "Files.json") == v["files"]
            for name, h in get(f / "Files.json").items():
                assert Path(name).name == name and sha(f / name) == h
                count += 1
            r = get(f / "Evaluation.json")
            gate(r["qc"])
            assert r["master"] == v["master"] == sha(f / "Master.wav")
            assert (
                r["end"] >= 48000 * SECONDS[i]
                and r["graph"]["frames"] == r["end"] + 192000
            )
            if i in (0, 14):
                assert r["end"] == 48000 * SECONDS[i]
            assert v["active"] >= minimum and v["null"] < -90
            score = get(f / "Score.json")
            assert fingerprint(score) == v["score"]
            plan = get(f / "Direction.json")
            a, b = [q["style"] for q in plan["plans"]]
            assert a["melody"] != b["melody"] and a["rhythm"] != b["rhythm"]
            assert plan["audit"]["references"] == 0
            used = get(f / "Applied.json")
            assert all(
                not (e["appliedFrame"] < g["end"] and e["releaseFrame"] > g["start"])
                for notes in used.values()
                for e in notes
                for g in r["pauses"]
            )
            assert all(g["peakDB"] < -70 for g in r["pauses"])
            assert v["contacts"] == sum(map(len, used.values()))
            assert len({t["audio"] for t in r["stems"].values()}) == v["active"]
            if kind == "original":
                before = r
                arc = plan["selected"]["style"]["arc"]
                notes = [e for line in used.values() for e in line]
                techniques = Counter(e["gesture"] for e in notes)
                events = get(f / "Ledger.json")
                roles = Counter(
                    e["payload"]["role"]
                    for e in events
                    if e["type"] == "direction.completed"
                )
                proof.update(
                    arc=arc,
                    roles=roles,
                    attacks=techniques,
                    tempo=score["tempo"],
                    tala=score.get("tala"),
                    sections=sorted({q["section"] for q in plan["seats"]}),
                    seatCount=len(used),
                    expressivePoints=sum(len(e["points"]) for e in notes),
                    maxOffset=max(e["appliedFrame"] - e["plannedFrame"] for e in notes),
                    styleChoice=plan["selected"]["variant"],
                )
            elif kind == "revised":
                seat = versions["edit"]["seat"]
                assert [
                    k
                    for k, t in before["stems"].items()
                    if t["audio"] != r["stems"][k]["audio"]
                ] == [seat]
                assert v["frozen"] == len(used) - 1 and v["master"] != before["master"]
                proof["dryChangeDB"] = round(
                    r["stems"][seat]["rms"] - before["stems"][seat]["rms"], 5
                )
            else:
                assert plan["selected"]["variant"] != proof["styleChoice"]
        results[key] = proof
        print(key, proof["dryChangeDB"], flush=True)
    blind = get(OUT / "PrivateKey.json")
    assert len(blind) == 36
    for name, item in blind.items():
        assert sha(OUT / "Blind" / name) == item["sha"]
    counts = Counter(v["project"] for v in blind.values())
    assert len(counts) == 30 and sorted(counts.values()) == [1] * 24 + [2] * 6
    write(
        folder / "PHASE_6B_AUDIT.json",
        {"files": count, "blind": len(blind), "receipts": results},
    )


if __name__ == "__main__":
    check()
