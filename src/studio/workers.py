"""Only pinned studio and piano processes. No project-provided executables."""

import json
import os
import subprocess
import time
import wave
from pathlib import Path

from .inventory import relink, sha
from .score import ensure, fingerprint
from .smf import export_midi
from .store import child, uid

BANK = json.loads(Path(__file__).with_name("bank.json").read_text())
PIANO = "UprightPianoKW-small-20190703.sf2"


def piano_files(lab):
    root = lab
    for folder in ("fluid", "fluidsynth-v2.6.4-win10-x64-cpp11", "bin"):
        root = child(root, folder)
    return root, {**BANK["fluid"], PIANO: BANK["sf2"]}


def quarantine(p):
    p.need("CONTROL_PLUGINS")
    p.db.execute(
        "CREATE TABLE IF NOT EXISTS quarantine(hash TEXT PRIMARY KEY,reason TEXT)"
    )
    return dict(p.db.execute("SELECT * FROM quarantine"))


def review(p, key):
    p.need("CONTROL_PLUGINS")
    if not p.grant.human:
        raise PermissionError("human retest only")
    with p.tx():
        ensure(key in quarantine(p), "unknown binary")
        p.db.execute("DELETE FROM quarantine WHERE hash=?", (key,))
        p._emit("audio.recovered", uid(), {"binary": key})


def run_worker(p, exe, key, args, stage, job, cancel=lambda: False, timeout=45):
    p.need("CONTROL_PLUGINS")
    ensure(key not in quarantine(p), "quarantined binary")
    ensure(sha(exe) == key, "worker changed")
    env = {
        k: os.environ[k] for k in ("SystemRoot", "WINDIR", "LANG") if k in os.environ
    }
    env.update(HOME=str(stage), TEMP=str(stage), TMP=str(stage), USERPROFILE=str(stage))
    start = time.perf_counter()
    with (
        (stage / "diagnostic").open("wb") as log,
        subprocess.Popen(
            [str(exe.resolve()), *args],
            cwd=stage,
            env=env,
            stdin=subprocess.DEVNULL,
            stdout=log,
            stderr=subprocess.STDOUT,
            close_fds=True,
        ) as proc,
    ):
        failure = ""
        try:
            while proc.poll() is None:
                if cancel():
                    raise InterruptedError("cancelled")
                if time.perf_counter() - start > timeout or log.tell() > 65536:
                    failure = "deadline or output budget"
                    break
                time.sleep(0.01)
            if proc.returncode:
                failure = f"worker exit {proc.returncode}"
        finally:
            if proc.poll() is None:
                proc.kill()
                proc.wait()
        if failure:
            with p.tx():
                p.db.execute(
                    "INSERT OR REPLACE INTO quarantine VALUES (?,?)", (key, failure)
                )
                p._emit("worker.quarantined", job, {"binary": key, "reason": failure})
            raise RuntimeError(failure)
        p.need("CONTROL_PLUGINS")
        return round((time.perf_counter() - start) * 1000, 3)


def piano(p, lab, score, stage, rate, job, cancel=lambda: False):
    p.need("CONTROL_PLUGINS")
    ensure(
        os.name == "nt" and rate in (44100, 48000), "unqualified FluidSynth platform"
    )
    ensure(
        len(score["parts"]) == 1 and score["parts"][0]["instrument"] == "Piano",
        "expected upright",
    )
    root, files = piano_files(lab)
    # Copy a verified private closure. Neither DLL lookup nor configuration uses the project.
    for name, key in files.items():
        path = relink(lab if name == PIANO else root, name, key)
        with child(stage, name).open("xb") as dst:
            dst.write(path.read_bytes())
        relink(stage, name, key)
    midi, report = export_midi(score)
    (stage / "input.mid").write_bytes(midi)
    (stage / "empty.cfg").write_bytes(b"")
    args = [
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
        "upright.wav",
        "-T",
        "wav",
        "-O",
        "s16",
        PIANO,
        "input.mid",
    ]
    ms = run_worker(
        p, stage / "fluidsynth.exe", files["fluidsynth.exe"], args, stage, job, cancel
    )
    with wave.open(str(stage / "upright.wav")) as source:
        ensure(
            (source.getframerate(), source.getnchannels(), source.getsampwidth())
            == (rate, 2, 2),
            "piano format",
        )
        frames = source.getnframes()
        ensure(0 < frames <= rate * 630, "piano length")
        pcm = source.readframes(frames)
        ensure(len(pcm) == frames * 4 and any(pcm), "empty or truncated piano")
        (stage / "piano.raw").write_bytes(pcm)
    return {
        "files": files,
        "preset": [0, 0],
        "build": "FluidSynth 2.6.4",
        "ms": ms,
        "frames": frames,
        "args": args,
        "report": report,
        "midi": sha(stage / "input.mid"),
        "pcm": sha(stage / "piano.raw"),
        "state": fingerprint([args, files]),
    }
