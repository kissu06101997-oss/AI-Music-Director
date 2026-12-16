import unittest

from tests.stress import run_stress


class Safety(unittest.TestCase):
    def test_r07(self):
        self.assertEqual(len(run_stress()["cases"]), 100)
