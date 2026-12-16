import unittest

from studio.mastering import PROFILE, TOOLS, gate


def corruptions(good=None, check=gate):
    good = good or {
        "profile": PROFILE,
        "tools": TOOLS,
        "rights": True,
        "provenance": True,
        "frames": 100,
        "expected": 100,
        "container": ["wav", "pcm_s24le", 48000, 2, 24],
        "origin": 0,
        "dropouts": 0,
        "complete": True,
        "invalid": 0,
        "peak": 0.5,
        "residualPeakDB": -120,
        "integratedLUFS": -23,
        "truePeakDBTP": -2,
    }
    gate(good)
    rejected = []
    for name, value in {
        "profile": "other",
        "tools": {},
        "rights": False,
        "provenance": False,
        "frames": 99,
        "container": ["mp3"],
        "dropouts": 1,
        "origin": 2,
        "complete": False,
        "invalid": 1,
        "peak": 1,
        "residualPeakDB": -89,
        "integratedLUFS": -21,
        "truePeakDBTP": -0.9,
    }.items():
        try:
            check(dict(good, **{name: value}))
        except ValueError:
            rejected.append(name)
        else:
            raise AssertionError(name)
    return rejected


class Delivery(unittest.TestCase):
    def test_hard_stops(self):
        self.assertEqual(len(corruptions()), 14)
