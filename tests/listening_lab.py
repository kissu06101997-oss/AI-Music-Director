"""Package lossless listening copies and verify revised float masters separately."""

import json
import subprocess
import wave
from pathlib import Path

from studio.inventory import sha

from . import recall_lab
from .acoustic_lab import ROOT
from .audio_lab import independent, save


def package(project):
    qc = {v: independent(project, v) for v in ["Original", "Revised"]}
    qc["revision"] = json.loads((project / "comparison.json").read_bytes())
    qc["twin"] = json.loads((project / "twin.json").read_bytes())
    assert qc["revision"]["unchangedStems"] == 7
    save("PHASE_5_FINAL_AUDIO", qc)
    dest = ROOT / "Listen"
    dest.mkdir(exist_ok=False)
    sources = []
    for p in sorted((ROOT / "Final").glob("*.wav")):
        sources.append((p, p.stem, 0, 24))
        if p.stem in ("Tabla", "Veena", "Violin", "Bass"):
            sources.append((ROOT / "Before" / p.name, p.stem + "-before", 0, 24))
    for label in ("Original", "Revised"):
        sources.extend(
            [
                (project / label / "Reference.wav", "Mix-" + label, 0, 84),
                (project / label / "Cello.wav", "Cello-bars17-24-" + label, 40, 20),
            ]
        )
    for p, name, start, secs in sources:
        target = dest / (name + ".wav")
        subprocess.run(
            [
                "ffmpeg",
                "-nostdin",
                "-v",
                "error",
                "-n",
                "-i",
                str(p),
                "-ss",
                str(start),
                "-t",
                str(secs),
                "-af",
                "volume=3,aresample=osf=s16:dither_method=triangular",
                "-c:a",
                "pcm_s16le",
                str(target),
            ],
            check=True,
        )
        with wave.open(str(target)) as w:
            assert (
                w.getframerate(),
                w.getsampwidth(),
                w.getnchannels(),
                w.getnframes(),
            ) == (48000, 2, 2, 48000 * secs)
    files = {
        p.relative_to("renders").as_posix(): {
            "bytes": p.stat().st_size,
            "sha256": sha(p),
        }
        for folder in (dest, ROOT / "Before", ROOT / "Final", project)
        for p in sorted(folder.rglob("*"))
        if p.is_file()
    }
    save("PHASE_5_FINAL_FILES", files)
    recall_lab.run("R08_FINAL")


if __name__ == "__main__":
    package(Path("renders/EveningCourtyardFinal"))
