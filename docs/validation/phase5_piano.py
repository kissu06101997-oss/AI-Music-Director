"""Optional Windows experiment only. Reviewed local inputs, no downloads or device I/O."""

import hashlib
import json
import subprocess
import sys
import tempfile
import wave
from array import array
from pathlib import Path

from studio.score import fingerprint
from studio.smf import export_midi
from tests.corpus import fixture


def sha(data):
    return hashlib.sha256(data).hexdigest()


def probe():
    lab = Path(".local/lab5").resolve()
    exe = lab / "fluid/fluidsynth-v2.6.4-win10-x64-cpp11/bin/fluidsynth.exe"
    bank = lab / "UprightPianoKW-small-20190703.sf2"
    if (
        sha(bank.read_bytes())
        != "cf2a98eb38a32c4954b4b6e2caae4112d62dd8e892eceefdd7942b0e7d01ac2f"
    ):
        raise ValueError("unexpected bank")
    score = fixture(2)
    midi = export_midi(score)[0]
    results = []
    with tempfile.TemporaryDirectory(dir=lab) as root:
        Path(root, "input.mid").write_bytes(midi)
        Path(root, "empty.cfg").write_bytes(b"")
        for rate in (44100, 48000):
            for i in range(3):
                name = f"{rate}-{i}.wav"
                proc = subprocess.run(
                    [
                        str(exe),
                        "-ni",
                        "-f",
                        "empty.cfg",
                        "-R",
                        "0",
                        "-C",
                        "0",
                        "-r",
                        str(rate),
                        "-F",
                        name,
                        "-T",
                        "wav",
                        "-O",
                        "s16",
                        str(bank),
                        "input.mid",
                    ],
                    cwd=root,
                    capture_output=True,
                    timeout=45,
                    check=True,
                )
                with wave.open(str(Path(root, name))) as src:
                    frames = src.getnframes()
                    if (src.getnchannels(), src.getsampwidth(), src.getframerate()) != (
                        2,
                        2,
                        rate,
                    ):
                        raise ValueError("format")
                    pcm = src.readframes(frames)
                values = array("h", pcm)
                if sys.byteorder != "little":
                    values.byteswap()
                peak = max(map(abs, values))
                if not 0 < peak < 32767:
                    raise ValueError("range")
                results.append(
                    {
                        "rate": rate,
                        "frames": frames,
                        "peak": peak,
                        "pcm": sha(pcm),
                        "firstAbove32": next(
                            j // 2 for j, x in enumerate(values) if abs(x) > 32
                        ),
                        "stderr": proc.stderr.decode(errors="replace").replace(
                            str(lab), "<lab>"
                        )[:400],
                    }
                )
    return {
        "score": fingerprint(score),
        "midi": sha(midi),
        "sf2": sha(bank.read_bytes()),
        "binaries": {
            p.name: sha(p.read_bytes())
            for p in exe.parent.iterdir()
            if p.suffix in (".dll", ".exe")
        },
        "results": results,
    }


if __name__ == "__main__":
    print(json.dumps(probe(), indent=2))
