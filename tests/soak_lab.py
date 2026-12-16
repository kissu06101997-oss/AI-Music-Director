"""Measure offline stress including a full ten-minute native timeline."""

import json
import time
from concurrent.futures import ThreadPoolExecutor
from tempfile import TemporaryDirectory

from studio.audio_service import BUILD, LAB
from studio.build_audio import binary
from studio.render import compile_part, print_part, profile
from studio.score import blank, note, part
from studio.store import Project, owner

from .acoustic_lab import study


def stress(voices=1, bars=1):
    s = blank()
    s["bars"] = bars
    track = part("Synth")
    s["parts"] = [track]
    for i in range(bars):
        for j in range(voices):
            track["notes"].append(
                note(
                    f"N{i}_{j}",
                    i * 4,
                    3,
                    39 + j % 44,
                    i + 1,
                    velocity=17,
                    voice=str(j + 1),
                )
            )
    return s


def trial(s):
    with TemporaryDirectory() as tmp, Project(tmp, "Run", owner("Run"), True) as p:
        t = s["parts"][0]
        model = t["instrument"]
        plan = compile_part(s, t, 48000, profile(model), binary(BUILD)[1]["binary"])
        wall = time.perf_counter()
        qc = print_part(p, BUILD, LAB, p.path / "trial", s, t, plan, "J", lambda: False)
        qc["elapsed"] = time.perf_counter() - wall
        qc["instrument"] = model
        return qc


def measure():
    rows = {}
    for n in (1, 8, 32, 64):
        rows[n] = trial(stress(n))
    s = stress(65)
    try:
        compile_part(s, s["parts"][0], 48000, profile("Synth"), "b" * 64)
    except ValueError as error:
        assert "exhaustion" in str(error)
    else:
        raise AssertionError("voice limit")
    concurrent = []
    for n in (1, 2, 4):
        for trial_id in (1, 2):
            start = time.perf_counter()
            with ThreadPoolExecutor(max_workers=n) as pool:
                records = list(
                    pool.map(
                        trial,
                        [study(i) for i in ["Veena", "Cello", "Tabla", "Violin"][:n]],
                    )
                )
            concurrent.append(
                {
                    "workers": n,
                    "trial": trial_id,
                    "wall": time.perf_counter() - start,
                    "jobs": records,
                }
            )
    return {
        "polyphony": rows,
        "65Rejected": True,
        "concurrent": concurrent,
        "long": trial(stress(1, 300)),
        "streaming": None,
        "driverUnderruns": None,
        "note": "Offline fixed blocks. First/repeat processes without OS cache control.",
    }


if __name__ == "__main__":
    print(json.dumps(measure(), indent=2))
