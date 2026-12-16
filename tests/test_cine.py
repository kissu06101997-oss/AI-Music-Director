import unittest

from studio.cine_data import (
    clearance,
    compile_line,
    contact,
    migrate_style,
    roster,
    scope,
    seat,
)
from studio.score import blank, fingerprint, note, part


class Records(unittest.TestCase):
    def test_seats_and_migration(self):
        cap = {"id": "A", "family": "keys", "rights": "original"}
        a, b = [seat(s, "A", "hook", cap) for s in ("S01", "S02")]
        roster([a, b], {"A": cap})
        self.assertRaises(ValueError, roster, [a, a], {"A": cap})
        self.assertRaises(ValueError, roster, [a], {"A": dict(cap, rights="new")})
        self.assertRaises(PermissionError, clearance, [cap], {fingerprint(cap)})
        old = {"schema": "style/1.0", "sources": []}
        migrated = migrate_style(old)
        old["sources"].append(1)
        self.assertFalse(migrated["original"]["sources"])
        self.assertRaises(ValueError, migrate_style, dict(old, schema="style/2"))

    def test_contacts(self):
        cap = {
            "id": "S01",
            "family": "keys",
            "techniques": ["key"],
            "range": [55, 70],
            "polyphony": 1,
            "effectors": ["left"],
            "maxSeconds": 4,
            "recoveryMs": 20,
        }
        r = seat("S01", "S01", "hook", cap)
        s = blank()
        s["meters"][0]["numerator"] = 3
        self.assertEqual(scope(s, 1, 1), (0, 3))
        line = part("S01")
        n = note("n")
        line["notes"] = [n]
        c = contact(n, r, cap, "key", "left", 0)
        self.assertEqual(compile_line(s, line, r, cap, [c])[0]["end"], 24000)
        for bad in [
            dict(c, seat="S02"),
            dict(c, extra=0),
            dict(c, gesture="voice"),
            dict(c, position=1200),
        ]:
            self.assertRaises(ValueError, compile_line, s, line, r, cap, [bad])
