"""Check the dry graph with eight real stems and silent replacements."""

import json
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

from studio.audio_service import BUILD
from studio.inventory import sha
from studio.render import execute, sum_plan
from studio.store import Project, owner


def measure(base):
    manifest = json.loads((base / "manifest.json").read_bytes())
    frames = 48000 * 84
    with TemporaryDirectory() as root, Project(root, "Mute", owner("Mute"), True) as p:
        zero = p.path / "zero"
        zero.write_bytes(bytes(frames * 8))
        sources = {}
        for name, key in manifest["receipt"]["stems"].items():
            if name == "Reference":
                continue
            path = base / (name + ".wav")
            assert sha(path) == key
            target = p.path / (name + ".raw")
            subprocess.run(
                [
                    "ffmpeg",
                    "-v",
                    "error",
                    "-n",
                    "-i",
                    str(path),
                    "-f",
                    "f32le",
                    str(target),
                ],
                check=True,
            )
            assert target.stat().st_size == frames * 8
            sources[name] = target
        assert len(sources) == 8

        def mix(label, inputs):
            with TemporaryDirectory(dir=p.path) as stage:
                return execute(
                    p,
                    BUILD,
                    Path(stage),
                    sum_plan(48000, frames),
                    label,
                    lambda: False,
                    [(f, 0) for f in inputs],
                )

        results = {}
        for name, own in sources.items():
            solo = mix("Solo", [f if f == own else zero for f in sources.values()])
            muted = mix("Muted", [zero if f == own else f for f in sources.values()])
            omitted = mix("Omitted", [f for f in sources.values() if f != own])
            assert solo["pcm"] == sha(own)
            assert muted["pcm"] == omitted["pcm"] != solo["pcm"]
            results[name] = {
                "source": sha(own),
                "solo": solo["pcm"],
                "muted": muted["pcm"],
                "omitted": omitted["pcm"],
            }
        return {
            "scope": "EveningCourtyardFinal dry unity graph. Zero PCM replaces each muted path. No sends or live mute switch.",
            "frames": frames,
            "rate": 48000,
            "worker": solo["worker"],
            "checks": results,
        }


if __name__ == "__main__":
    print(json.dumps(measure(Path("renders/EveningCourtyardFinal/Original")), indent=2))
