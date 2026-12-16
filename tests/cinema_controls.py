"""Owner-independent control studies. Reads prior sessions without changing their decisions."""

import time
from pathlib import Path
from tempfile import TemporaryDirectory

from studio.cine_dsp import np, preflight
from studio.cine_mix import mix, mono, print_seats
from studio.cine_replay import seek, stream
from studio.cine_voices import registry
from studio.cinema import reopen
from studio.inventory import sha
from studio.score import fingerprint
from studio.store import Project, owner

from .cinema_lab import OUT, ROOT, receipt, write
from .phase6_lab import MAIN, isolation
from .test_style import evidence


def control():
    with Project(ROOT, "T01", owner("T01")) as p:
        p.need("EXPORT_FILES")
        base = p.head
        r = receipt(p, base)
        _rec, _s, _plan, rows, events = reopen(p, base)
        t = time.perf_counter()
        items = stream(p, base)
        for frame in [0, 238000, 900000, 1400000, 2550000, r["graph"]["frames"]]:
            state = seek(items, frame)
            assert state == seek(items[: state["offset"]], frame)
        assert not state["active"] and not seek(items, 2540000)["active"]
        elapsed = time.perf_counter() - t
        try:
            stream(p, base, {"Dappu"})
        except PermissionError:
            pass
        else:
            raise AssertionError()
        with Project(ROOT, "T01", owner("T01")) as again:
            replay = stream(again, base)
            assert replay == items
            assert items[:500] + replay[500:] == items
        caps = registry()
        for k in r["rights"]:
            preflight(caps[k])
        frames = r["graph"]["frames"]
        gaps = [(v["start"], v["end"]) for v in r["pauses"]]
        # Drop excess onsets only, without moving the other voices, gains or tempo.
        before = sum(
            1920000 <= e["plannedFrame"] < 2240000
            for line in events.values()
            for e in line
        )
        kept = 0
        for k, v in events.items():
            line = []
            for e in v:
                at = e["plannedFrame"]
                if 2240000 <= at < 2480000:
                    if k in ("S01", "S02") and at % 10000:
                        continue
                    if k in ("S05", "S10", "S12"):
                        continue
                    kept += 1
                line.append(e)
            events[k] = line
        assert kept / 12 <= before / 16
        with TemporaryDirectory(dir=p.path) as tmp:
            stage = Path(tmp)
            stems = print_seats(
                p, stage, rows, caps, events, frames, gaps, r["stems"], lambda: False
            )
            graph = mix(p, stage, rows, stems, frames, gaps)
            assert graph["roles"] == r["graph"]["roles"]
            target = OUT / "T01" / "NoRise.wav"
            if not target.exists():
                target.write_bytes((stage / "Reference.wav").read_bytes())
            assert sha(target) == graph["reference"]
        a = mono(OUT / "T01/original/S01-Dappu.wav", frames)
        b = mono(OUT / "T01/revised/S01-Dappu.wav", frames)
        diff = np.flatnonzero(a != b)
        assert 2400000 <= diff[0] < diff[-1] < 2540000
        return {
            "applied": len(items) // 2,
            "replayDigest": fingerprint(replay),
            "readSeekSeconds": elapsed,
            "recoveredAt": 500,
            "bar31First": int(diff[0]),
            "bar31Last": int(diff[-1]),
            "before": before / 16,
            "control": kept / 12,
            "controlSHA": sha(target),
        }


def main():
    with Project(Path("sessions/Director").resolve(), MAIN, owner(MAIN)) as p:
        revs = [e["revision"] for e in p.events(kind="mix.evaluated")]
        cello = isolation(p, revs, Path("renders/Director") / MAIN)
    results = {"cello": cello, "screen": evidence(), "hero": control()}
    write(Path("docs/validation/PHASE_6B_CONTROLS.json"), results)
    print(results["hero"])


if __name__ == "__main__":
    main()
