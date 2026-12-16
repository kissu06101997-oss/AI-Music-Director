"""Independent patch discovery, automation and recall lab. No stem reuse."""

import platform
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory

from studio.audio_service import BUILD, LAB, inventory, read_json, receipt, render
from studio.ensemble import point
from studio.music_service import load, save_music
from studio.render import compile_part, print_part, profile
from studio.score import blank, fingerprint, note, part, validate
from studio.store import Project, owner

from .audio_lab import save


def controls():
    s = blank()
    for name, pitch in zip(
        ["Piano", "Violin", "Cello", "Bass", "Percussion", "Synth", "Tabla", "Veena"],
        [69, 64, 50, 36, 72, 69, 57, 57],
        strict=True,
    ):
        voice = part(name, {"Tabla": "tabla", "Veena": "carnatic"}.get(name, "western"))
        n = note(
            "note" + name,
            0,
            2,
            pitch,
            points=[point("cc11", 0, 20), point("cc11", 1, 125), point("cc11", 2, 88)],
        )
        if name == "Tabla":
            n.update(technique="stroke", bol="Dhin")
        voice["notes"].append(n)
        s["parts"].append(voice)
    return validate(s)


def reference_check(p, r, rate, folder):
    s = load(p, p.head)
    all_plans = read_json(p, r["provenance"]["plans"])
    found = inventory(p, rate=rate)
    result = {}
    for item in s["parts"]:
        pid = item["id"]
        binding = all_plans[pid]
        assert found[pid]["status"] == "Available"
        state = r["parts"][pid]
        qc = state["qc"]
        restored = compile_part(
            s, item, rate, binding["patch"], r["receipt"]["backend"]
        )
        assert restored["binding"] == state["binding"]
        runs = []
        for i in range(3):
            test = deepcopy(item)
            if i == 2:
                test["notes"][0]["points"] = []
            score = dict(s, parts=[test])
            plan = compile_part(
                score, test, rate, profile(pid), r["receipt"]["backend"]
            )
            stage = folder / (pid + str(i))
            data = print_part(
                p, BUILD, LAB, stage, score, test, plan, "recall", lambda: False
            )
            runs.append(data["pcm"])
        assert qc["pcm"] == runs[0] == runs[1] and runs[1] != runs[2], pid
        missing = dict(binding["patch"], id=pid + ".missing")
        try:
            compile_part(s, item, rate, missing, r["receipt"]["backend"])
        except ValueError as exc:
            assert "missing approved patch" in str(exc)
        else:
            raise AssertionError("missing patch accepted")
        assert fingerprint(s) == r["score"]
        result[pid] = {
            "inventory": found[pid],
            "binding": state["binding"],
            "state": binding["patch"]["state"],
            "printed": qc["pcm"],
            "reopened": runs[:2],
            "withoutCC11": runs[-1],
            "missingPatchRejected": True,
            "resources": {
                k: qc[k] for k in ("wallMs", "readBytes", "cpuMs", "peakKiB")
            },
            "engine": qc["worker"]["binary"],
            "external": qc.get("external", {}).get("files"),
        }
    return result


def run(name="R08"):
    rows = {}
    for rate in (44100, 48000):
        with TemporaryDirectory() as work:
            with Project(work, "Recall", owner("Recall"), True) as p:
                base = save_music(p, p.head, controls())
                rev = render(p, base, rate)
            with Project(work, "Recall", owner("Recall")) as p:
                assert rev == p.head
                rows[rate] = reference_check(p, receipt(p), rate, Path(work))
    save(
        name,
        {
            "scope": "reviewed local stereo patches, 256-frame offline, no plugin instrument claim",
            "os": platform.platform(),
            "compilerHost": platform.machine(),
            "score": fingerprint(controls()),
            "rates": rows,
        },
    )


if __name__ == "__main__":
    run()
