import json
import unittest
from pathlib import Path

from tests.corpus import run_corpus


class Corpus(unittest.TestCase):
    def test_r03(self):
        result = run_corpus()
        self.assertEqual(len(result["cases"]), 20)
        path = Path(__file__).resolve().parents[1] / "docs/validation/R03.json"
        self.assertEqual(result, json.loads(path.read_text(encoding="utf8")))
