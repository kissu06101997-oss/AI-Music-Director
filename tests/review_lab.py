"""Prepare private, randomized engineer forms and musician excerpts. No automatic votes."""

import json
import secrets
import shutil
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

from studio.inventory import sha
from studio.listening import meter
from studio.mastering import tool
from studio.score import ensure

from .phase6_lab import BRIEFS, MAIN, save


def order(rng):
    indices = [0, 1, 2, 3, rng.randrange(4)]
    rng.shuffle(indices)
    return [(i, rng.randrange(2)) for i in indices]


def build(source, output):
    manifest = json.loads((source / "Manifest.json").read_text())
    output.mkdir(exist_ok=False)
    ffmpeg = tool("ffmpeg")
    seen = set()

    def cut(file, dst, start, stop, gain=0):
        if file not in seen:
            ensure(
                sha(file) == manifest[file.relative_to(source).as_posix()],
                "changed input",
            )
            seen.add(file)
        subprocess.run(
            [
                ffmpeg,
                "-v",
                "error",
                "-nostdin",
                "-n",
                "-protocol_whitelist",
                "file",
                "-f",
                "wav",
                "-i",
                str(file),
                "-map_metadata",
                "-1",
                "-af",
                f"atrim=start_sample={start}:end_sample={stop},asetpts=PTS-STARTPTS,volume={gain}dB",
                "-bitexact",
                "-c:a",
                "pcm_s24le",
                str(dst),
            ],
            check=True,
            timeout=30,
        )
        return meter(dst)

    report = {
        "reviewed": False,
        "rate": 48000,
        "source": sha(source / "Manifest.json"),
        "playerExcerpts": {},
        "engineers": [],
        "engineerClipFrames": 240000,
    }
    solo = {
        "GlassKites": ("Violin", "Cello"),
        "RainSteps": ("Tabla", "Veena"),
        "MorningBird": ("Veena", "Percussion"),
    }
    for name, players in solo.items():
        folder = output / name
        folder.mkdir()
        block = source / name / "Original"
        bpm = BRIEFS[name][1]["bpm"]
        tasks = [("Master", i, 2) for i in range(0, 16, 2)] + [
            (players[0], 4, 4),
            (players[1], 8, 4),
        ]
        form = []
        for i, (part, bar, bars) in enumerate(tasks, 1):
            start, end = [round(x * 240 * 48000 / bpm) for x in (bar, bar + bars)]
            dst = folder / f"{i:02}.wav"
            stats = cut(block / (part + ".wav"), dst, start, end)
            ensure(stats["truePeakDBTP"] < 0, "clip")
            form.append(
                {
                    "file": dst.name,
                    "part": part,
                    "startFrame": start,
                    "endFrame": end,
                    "firstBar": bar + 1,
                    "lastBar": bar + bars,
                    "idiom": None,
                    "playability": None,
                    "impossibleGestures": None,
                    "timedFindings": [],
                }
            )
        save(
            folder / "Ballot.json",
            {"reviewer": None, "credentials": None, "ratings": form},
        )
        report["playerExcerpts"][name] = len(form)

    rng = secrets.SystemRandom()
    keys = {}
    with TemporaryDirectory(dir=output) as temp:
        pairs = []
        for i in range(4):
            a = (40 + 5 * i) * 48000
            pair = []
            for version in ("Original", "Revised"):
                file = source / MAIN / version / "Master.wav"
                raw = Path(temp) / f"{version}{i}.wav"
                orig = cut(file, raw, a, a + 240000)
                dst = Path(temp) / f"trim{version}{i}.wav"
                gain = -24 - orig["integratedLUFS"]
                stats = cut(file, dst, a, a + 240000, gain)
                ensure(stats["truePeakDBTP"] <= -1, "review peak")
                pair.append(
                    (
                        dst,
                        {
                            "version": version,
                            "gainDB": gain,
                            "startFrame": a,
                            "lufs": stats["integratedLUFS"],
                            "sha256": sha(dst),
                        },
                    )
                )
            ensure(pair[0][1]["sha256"] != pair[1][1]["sha256"], "inaudible test pair")
            pairs.append(pair)
        for n in range(2):
            folder = output / f"Engineer{n + 1}"
            folder.mkdir()
            key = []
            ballot = []
            diffs = []
            for trial, (i, flip) in enumerate(order(rng), 1):
                row = {}
                for k, letter in enumerate("AB"):
                    src, item = pairs[i][k ^ flip]
                    dst = folder / f"{trial}{letter}.wav"
                    shutil.copyfile(src, dst)
                    ensure(sha(dst) == item["sha256"], "copy")
                    row[letter] = item
                delta = round(abs(row["A"]["lufs"] - row["B"]["lufs"]), 3)
                ensure(delta <= 0.2, "level mismatch")
                diffs.append(delta)
                key.append(row)
                ballot.append(
                    {
                        "trial": trial,
                        "preference": None,
                        "firstFrame": None,
                        "lastFrame": None,
                        "severity": None,
                        "finding": None,
                    }
                )
            save(
                folder / "Ballot.json",
                {"reviewer": None, "monitoring": None, "trials": ballot},
            )
            keys[folder.name] = key
            report["engineers"].append(
                {"pairs": 5, "repeats": 1, "maxDeltaLU": max(diffs)}
            )
    save(output / "CoordinatorOnly.json", keys)
    save(
        output / "Inventory.json",
        {
            p.relative_to(output).as_posix(): sha(p)
            for p in sorted(output.rglob("*.wav"))
        },
    )
    report["inventory"] = sha(output / "Inventory.json")
    save(output / "Readiness.json", report)


if __name__ == "__main__":
    build(Path(sys.argv[1]), Path(sys.argv[2]))
