import json
import unittest
from pathlib import Path

from tests.stress import run_stress


class Safety(unittest.TestCase):
    def test_r07(self):
        result = run_stress()
        self.assertEqual(len(result["cases"]), 100)
        path = Path(__file__).resolve().parents[1] / "docs/validation/R07.json"
        self.assertEqual(result, json.loads(path.read_text(encoding="utf8")))
