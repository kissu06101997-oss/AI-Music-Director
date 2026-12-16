import unittest
from tempfile import TemporaryDirectory

from studio.commission import check_render, commission, feedback
from studio.director import document, plan_scope, propose
from studio.notation import export_xml
from studio.players import check_line
from studio.score import fingerprint
from studio.smf import export_midi
from studio.store import Project, owner

from .test_director import REQUEST
from .test_style import source


class Ensemble(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = tmp.name

    def test_ensemble(self):
        for system in ("western", "mixed", "hindustani", "carnatic"):
            with (
                self.subTest(system=system),
                Project(self.root, system, owner(system), True) as p,
            ):
                b = propose(p, p.head, "a", dict(REQUEST, tradition=system, bars=4))
                r = commission(p, b, "b", 0, draft=True)
                s = document(p, r, "score")
                check_render(p, r, s)
                self.assertTrue(export_midi(s)[0])
                self.assertTrue(export_xml(s)[0])
                tracks = {t["id"]: t for t in s["parts"]}
                if "Veena" in tracks:
                    self.assertIn(
                        "gamaka" if system == "carnatic" else "meend",
                        [n["gesture"] for n in tracks["Veena"]["notes"]],
                    )
                    self.assertEqual(tracks["Veena"]["notes"][-1]["sounding"], 60)
                if "Tabla" in tracks:
                    self.assertEqual(tracks["Tabla"]["notes"][0]["bol"], "Dha")
                caps = document(p, r, "capabilities")
                for name, t in tracks.items():
                    t["notes"][0]["sounding"] = 0
                    self.assertRaises(ValueError, check_line, t, caps[name])

    def test_disposition(self):
        with Project(self.root, "P", owner("P"), True) as p:
            b = propose(p, p.head, "a", dict(REQUEST, tradition="western", bars=4))
            refs = [source([60] * 8)]
            self.assertRaises(PermissionError, commission, p, b, "b", 1, refs)
            p.approve(b, "sources:" + fingerprint(refs))
            p.approve(b, plan_scope(p, b, 1))
            r = commission(p, b, "b", 1, refs)
            s = document(p, r, "score")
            self.assertRaises(PermissionError, check_render, p, r, s)
            p.approve(r, "originality:" + fingerprint(document(p, r, "audit")))
            check_render(p, r, s)
            after = feedback(
                p,
                r,
                "rev",
                {
                    "pid": "Cello",
                    "first": 1,
                    "last": 2,
                    "technique": "accent",
                    "velocity": 84,
                },
            )
            self.assertRaises(
                PermissionError, check_render, p, after, document(p, after, "score")
            )
            self.assertRaises(ValueError, p.approve, r, "stale")
