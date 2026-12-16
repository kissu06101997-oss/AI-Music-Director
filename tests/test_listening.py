import random
import unittest

from studio.listening import WINDOW, diagnose


def evidence():
    rng = random.Random(612)
    ref = [rng.uniform(-0.12, 0.12) for i in range(6 * WINDOW)]
    assert not diagnose(ref, ref)
    results = []
    for kind in ("clip", "silence", "polarity", "offset"):
        for i in range(1, 4):
            start = i * WINDOW + 157
            x = ref.copy()
            lag = [0, -31, 11, 47][i]
            for k in range(start, start + 2 * WINDOW):
                x[k] = {
                    "clip": 1.0,
                    "silence": 0.0,
                    "polarity": -ref[k],
                    "offset": ref[k - lag],
                }[kind]
            reports = diagnose(x, ref)
            first = next(r for r in reports if r["kind"] == kind)
            assert abs(first["startFrame"] - start) <= WINDOW
            if kind == "offset":
                assert first["lagFrames"] == lag
            results.append({"expected": kind, "plantedFrame": start, "first": first})
    return {"seed": 612, "windowFrames": WINDOW, "rate": 48000, "results": results}


class Listening(unittest.TestCase):
    def test_review_order(self):
        from tests.review_lab import order

        for seed in range(20):
            trials = order(random.Random(seed))
            self.assertEqual(len(trials), 5)
            self.assertEqual({i for i, swap in trials}, set(range(4)))
            self.assertTrue(all(swap in (0, 1) for _, swap in trials))

    def test_twelve(self):
        self.assertEqual(len(evidence()["results"]), 12)
        self.assertEqual(diagnose([float("nan")], [0])[0]["kind"], "invalid")
        self.assertFalse(diagnose([0.0] * 200, [0.0] * 200))
