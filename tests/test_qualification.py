import unittest
from copy import deepcopy

from studio.render import compile_part, profile
from studio.score import validate

from .acoustic_lab import BOLS, study


class Qualification(unittest.TestCase):
    def test_studies(self):
        for name in (
            "Piano",
            "Bass",
            "Cello",
            "Violin",
            "Percussion",
            "Tabla",
            "Veena",
            "Synth",
        ):
            s = study(name)
            plan = compile_part(s, s["parts"][0], 48000, profile(name), "0" * 64)
            self.assertEqual(plan["end"], 960000)
            self.assertTrue(any(p["points"] for p in s["parts"][0]["notes"]))

    def test_strokes(self):
        s = study("Tabla", extended=True)
        part = s["parts"][0]
        plan = compile_part(s, part, 48000, profile("Tabla"), "0" * 64)
        self.assertEqual(set(BOLS), {v["technique"] for v in plan["voices"]})
        self.assertEqual(len({v["fields"][4] for v in plan["voices"]}), len(BOLS))
        invalid = deepcopy(s)
        invalid["parts"][0]["notes"][0]["bol"] = "unmapped"
        with self.assertRaises(ValueError):
            validate(invalid)

    def test_missing_accent_before_dispatch(self):
        from studio.inventory import bind_audio
        from studio.render import rights_for

        s = study("Cello")
        patch = profile("Cello")
        del patch["actions"]["accent"]
        with self.assertRaisesRegex(ValueError, "missing accent"):
            bind_audio(s, s["parts"][0], patch, "a" * 64, rights_for("Cello"))
