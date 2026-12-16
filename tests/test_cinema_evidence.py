"""Portable receipt invariants. These checks cannot replace private audio validation."""

import json
import unittest
from pathlib import Path

from studio.cine_voices import registry
from studio.score import fingerprint

from .test_cine import grid_cases


def data(name):
    return json.loads(
        (
            Path(__file__).parents[1] / "docs" / "validation" / f"PHASE_6B_{name}.json"
        ).read_text(encoding="utf8")
    )


class Evidence(unittest.TestCase):
    def test_productions(self):
        cues = data("PRODUCTIONS")["cues"]
        self.assertEqual(sorted(cues), [f"T{i:02}" for i in range(1, 16)])
        all_masters = set()
        for k, row in cues.items():
            a, b, c = [row[n] for n in ("original", "alternate", "revised")]
            self.assertLessEqual(abs(a["LUFS"] - b["LUFS"]), 0.2001)
            self.assertEqual(c["frozen"], a["active"] - 1)
            self.assertEqual(data("AUDIT")["receipts"][k]["seatCount"], a["active"])
            for v in [a, b, c]:
                all_masters.add(v["master"])
                self.assertLess(v["null"], -90)
                self.assertLessEqual(v["dBTP"], -1)
                self.assertLessEqual(abs(v["LUFS"] + 23), 0.5)
                self.assertGreater(v["contacts"], 0)
        self.assertEqual(len(all_masters), 45)
        hero = cues["T01"]["original"]
        self.assertEqual(hero["frames"], 3840000)
        pause = hero["pause"][0]
        self.assertEqual([pause["start"], pause["end"]], [2540000, 2560000])
        self.assertLess(pause["peakDB"], -70)
        self.assertLessEqual(pause["arrivalMS"], 10)
        self.assertGreaterEqual(hero["densityRatio"], 1.25)
        self.assertGreaterEqual(len(hero["entering"]), 2)
        for k in ["original", "revised"]:
            self.assertEqual(cues["T15"][k]["master"], data("SERIAL")[k]["master"])
            self.assertEqual(cues["T15"][k]["active"], 32)
            self.assertEqual(cues["T15"][k]["frames"], 5760000)

    def test_bank(self):
        caps = registry()
        entries = data("INSTRUMENTS")
        self.assertEqual(entries["qualified"], 0)
        self.assertEqual(set(caps), set(entries["players"]))
        counts = data("RATE_TRIALS")
        for name, cap in caps.items():
            self.assertEqual(fingerprint(cap), entries["players"][name]["digest"])
            for rate in ("44100", "48000"):
                self.assertEqual(
                    counts[name][rate]["cases"],
                    len(set(cap["range"])) * len(cap["techniques"]) * 3,
                )
        self.assertEqual(set(grid_cases()), set(data("GROOVES")["caseHashes"]))
