"""Reproduce the entire T15 in a disposable project, test cancellation and freeze recall."""

import sys
import time
from pathlib import Path
from tempfile import TemporaryDirectory

from studio.cine_mix import render
from studio.cinema import commission, revise
from studio.store import Project, owner

from .cinema_lab import OUT, receipt, write
from .cinema_package import get


def benchmark():
    index = get(OUT / "T15/index.json")
    spec = get(OUT / "T15/original/Session.json")
    result = {}
    with TemporaryDirectory() as root:
        with Project(Path(root), "Repeat", owner("Repeat"), True) as p:
            base = commission(p, p.head, "compose", spec["request"], spec["choice"])
            count = 0

            def stop():
                nonlocal count
                count += 1
                return count > 80

            try:
                render(p, base, "candidate", cancelled=stop)
            except InterruptedError:
                assert (
                    p.head == base and "master.cinema" not in p.snapshot()["artifacts"]
                )
            else:
                raise AssertionError()
        with Project(Path(root), "Repeat", owner("Repeat")) as p:
            for k in ["original", "revised"]:
                if k == "revised":
                    base = revise(p, p.head, "trim", **index["change"])
                start = time.perf_counter()
                v = receipt(
                    p, render(p, base, "candidate" if k == "original" else "reprint")
                )
                target = get(OUT / "T15" / k / "Evaluation.json")
                for field in ("master", "graph", "score", "stems"):
                    assert v[field] == target[field], field
                result[k] = {
                    "wallIncludingValidation": time.perf_counter() - start,
                    "render": v["wall"],
                    "cpu": v["cpu"],
                    "master": v["master"],
                    "read": v["load"],
                    "reused": sum(z["reused"] for z in v["stems"].values()),
                }
            assert p.validate()
    result["interruptedAfterPoll"] = count
    result["python"] = sys.version
    if sys.platform == "win32":
        import ctypes
        from ctypes import wintypes as w

        class Memory(ctypes.Structure):
            _fields_ = [
                ("cb", w.DWORD),
                ("faults", w.DWORD),
                ("peak", ctypes.c_size_t),
                ("more", ctypes.c_size_t * 7),
            ]

        m = Memory()
        m.cb = ctypes.sizeof(m)
        current = ctypes.windll.kernel32.GetCurrentProcess
        current.restype = w.HANDLE
        query = ctypes.windll.psapi.GetProcessMemoryInfo
        query.argtypes = [w.HANDLE, ctypes.POINTER(Memory), w.DWORD]
        assert query(current(), ctypes.byref(m), m.cb)
        result["peakWorkingSetBytes"] = m.peak
    write(Path("docs/validation/PHASE_6B_SERIAL.json"), result)
    print(result)


if __name__ == "__main__":
    benchmark()
