"""Native-rate isolated contacts. Package mastering remains 48 kHz only."""

from hashlib import sha256
from pathlib import Path

from studio.cine_dsp import np, perform, preflight, sample
from studio.cine_voices import registry

from .cinema_lab import write


def run():
    rows = {}
    for k, c in registry().items():
        if c["zones"]:
            try:
                preflight(dict(c, zones=[dict(c["zones"][0], sha="0" * 40)]))
            except ValueError:
                pass
            else:
                raise AssertionError()
        row = {}
        for rate in (44100, 48000):
            digest = sha256()
            count = 0
            for a in c["techniques"]:
                for pitch in sorted(set(c["range"])):
                    points = (
                        [
                            {"control": "bend", "at": t, "value": x}
                            for t, x in [("0/1", -3900), ("1/1", 0)]
                        ]
                        if a in ("meend", "gamaka")
                        else []
                    )
                    for velocity in (42, 78, 112):
                        ev = {
                            "note": "Test",
                            "start": 0,
                            "end": rate // 4,
                            "gesture": a,
                            "position": 225,
                            "pitch": pitch,
                            "velocity": velocity,
                            "points": points,
                            "duration": "1/1",
                            "effector": c["effectors"][0],
                        }

                        def play(event=ev, cap=c, hz=rate):
                            x, log = perform(cap, [event], hz, [], hz=hz)
                            assert not x[log[0]["releaseFrame"] :].any()
                            return x

                        first = play()
                        sample.cache_clear()
                        assert np.array_equal(first, play())
                        quieter = play(
                            dict(
                                ev,
                                points=points
                                + [{"control": "cc11", "at": "0/1", "value": 63}],
                            )
                        )
                        assert (
                            abs(
                                np.linalg.norm(quieter) / np.linalg.norm(first)
                                - 63 / 127
                            )
                            < 0.0001
                        )
                        if points:
                            assert not np.array_equal(
                                first,
                                play(
                                    dict(ev, points=[dict(x, value=0) for x in points])
                                ),
                            )
                        if c["backend"] == "modal":
                            assert not np.array_equal(
                                first, play(dict(ev, position=920))
                            )
                        digest.update(first.tobytes())
                        count += 1
            row[rate] = {"cases": count, "digest": digest.hexdigest()}
        rows[k] = row
    return rows


if __name__ == "__main__":
    a = run()
    out = Path("docs/validation/PHASE_6B_RATE_TRIALS.json")
    write(out, a)
    print(len(a), sum(row[48000]["cases"] for row in a.values()))
