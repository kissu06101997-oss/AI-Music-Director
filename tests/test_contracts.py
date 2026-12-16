import json
import unittest
from fractions import Fraction as F
from pathlib import Path

from studio import contracts as c
from studio import timing as t

fixtures = json.loads(Path(__file__).with_name("fixtures.json").read_text())


class Contracts(unittest.TestCase):
    def test_matrix(self):
        c.Draft202012Validator.check_schema(c.schema)
        self.assertEqual(fixtures.keys(), c.validators.keys())
        for k, v in fixtures.items():
            with self.subTest(k=k):
                for version in ["1.0", "0.9"]:
                    self.assertEqual(
                        c.encode(
                            c.decode(k, c.encode(dict(v, schema=k + "/" + version)))
                        ),
                        c.encode(v),
                    )
                for bad in [
                    {},
                    dict(v, unknown=True),
                    dict(v, schema=k + "/2.0"),
                    dict(v, schema=k + "/0.9", bad=True),
                ]:
                    self.assertRaises(ValueError, c.decode, k, c.encode(bad))

    def test_clock(self):
        for fps in [F(30000, 1001), F(24000, 1001), F(25)]:
            for f in range(0, 3000000, 137):
                self.assertLessEqual(abs(t.sample(f, fps) - f * 48000 / fps), F(1, 2))
                self.assertEqual(t.frames(t.timecode(f, fps), fps), f)
        self.assertEqual(t.bounds(0, 100, F(30000, 1001)), (0, 160160))
        self.assertEqual(
            t.musical(
                F(5),
                [fixtures["tempo"], dict(fixtures["tempo"], beat="4/1", bpm="60/1")],
            ),
            144000,
        )
        self.assertEqual(t.ticks(F(1, 3)), 320)
        self.assertRaises(ValueError, t.frames, "00:00:00:30", F(30))
