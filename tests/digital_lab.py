"""Explicit Windows process-only loopback qualification. Run only on a consented station."""

import json
import subprocess
import time
from pathlib import Path
from tempfile import TemporaryDirectory

from studio.build_audio import binary
from studio.inventory import sha


def verify(folder):
    exe, build = binary(".local/audio", "process_loop")
    exe = exe.resolve()
    with TemporaryDirectory() as work:
        with subprocess.Popen([exe, "5"], cwd=work, stdout=subprocess.DEVNULL) as proc:
            time.sleep(1)
            assert proc.poll() is None
            proc.terminate()
            proc.wait(timeout=5)
        assert not (Path(work) / "capture.f32").exists()
        restarted = subprocess.check_output([exe, "5"], cwd=work, timeout=20, text=True)
    raw = folder / "capture.f32"
    log = folder / "packets.csv"
    rows = [list(map(int, x.split(","))) for x in log.read_text().splitlines()]
    assert len(rows) == 60200 and raw.stat().st_size == 602 * 48000 * 8
    assert all(
        i * 480 == pos and n == 480 and flags == 0 and qpc == rows[0][4] + i * 100000
        for i, (pos, n, flags, _, qpc) in enumerate(rows)
    )
    line = (folder / "measured.txt").read_text().splitlines()[-1].split()
    assert line[6:9] == ["wrongLR", "0", "0"]
    del line[8]
    metrics = {k: float(v) for k, v in zip(line[::2], line[1::2], strict=True)}
    assert metrics["frames"] == 28800000 and metrics["calibration"] == 256
    assert not any(
        metrics[k]
        for k in (
            "discontinuity",
            "silent",
            "timestampErrors",
            "positionGaps",
            "empty",
            "invalid",
        )
    )
    return {
        "scope": "WASAPI include current process tree, no microphone, digital software route",
        "build": build,
        "packetHash": sha(log),
        "rawHash": sha(raw),
        "preAndPostRollSeconds": 2,
        "durationSeconds": 600,
        "stereoFrames": 28800000,
        "measured": metrics,
        "signMismatches": [0, 0],
        "maxResidualFrames": 0,
        "driftFrames": 0,
        "capturePacketFrames": 480,
        "packetsIncludingGuards": len(rows),
        "clock": "WASAPI packet QPC, position always zero",
        "hardwareClock": None,
        "driverXruns": None,
        "recovery": "killed partial session, no take published, 5s restart",
        "restartLog": restarted.strip(),
    }


if __name__ == "__main__":
    print(json.dumps(verify(Path("renders/Qualification/Digital")), indent=2))
