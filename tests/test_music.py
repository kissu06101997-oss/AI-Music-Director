import unittest
from fractions import Fraction as F

from studio import score as s
from studio.timing import musical, ticks
from tests.test_contracts import fixtures


def simple():
    x = s.blank()
    p = s.part("violin")
    p["notes"] = [s.note("n")]
    x["parts"] = [p]
    return x


class Music(unittest.TestCase):
    def test_migration(self):
        self.assertEqual(
            s.migrate(fixtures["score"])["parts"][0]["notes"][0]["sounding"], 60
        )
        self.assertRaises(ValueError, s.validate, dict(simple(), schema="scoreIR/2.0"))

    def test_bad_notes(self):
        for k, v in {
            "duration": "0/1",
            "onset": "-1/2",
            "voice": "",
            "measure": "M2",
            "sounding": 30,
            "technique": "nonsense",
            "written": {},
            "swara": "Sa",
        }.items():
            x = simple()
            x["parts"][0]["notes"][0][k] = v
            self.assertRaises(ValueError, s.validate, x)
        for d in ["1/0", "-1/2", "0.5", 0.3]:
            x = simple()
            x["parts"][0]["notes"][0]["duration"] = d
            self.assertRaises(ValueError, s.validate, x)

    def test_maps(self):
        x = simple()
        x.update(pickup="1/1", bars=3)
        x["meters"].append({"beat": "5/1", "numerator": 6, "denominator": 8})
        x["tempo"].append({"beat": "3/1", "bpm": "90/1"})
        self.assertEqual(s.address(s.validate(x), F(7)), ("M3", 2))
        for b in [F(0), F(3), F(7, 3), F(9000001, 3)]:
            self.assertEqual(s.from_ticks(ticks(b)), b)
            self.assertLessEqual(
                abs(s.from_samples(musical(b, x["tempo"]), x["tempo"]) - b), F(1, 48000)
            )
        x["meters"][1]["beat"] = "4/1"
        self.assertRaises(ValueError, s.validate, x)

    def test_profiles(self):
        for p in s.PROFILES.values():
            s.validate_profile(p)
        self.assertRaises(ValueError, s.validate_profile, dict(p, low=120, high=80))
        x = simple()
        x["locks"] = [{"part": "violin", "first": 1, "last": 1}]
        self.assertRaises(ValueError, s.edit, x, "violin", 1, 1, "accent")
