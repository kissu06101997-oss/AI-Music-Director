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


class Technique(unittest.TestCase):
    def test_breath_and_bow(self):
        from studio.players import phrase_budget
        from studio.score import blank, note, part

        tempo = blank()["tempo"]
        wind = part("Wind")
        wind["notes"] = [note("A", 0, 3), note("B", 3, 3)]
        self.assertRaises(ValueError, phrase_budget, wind, tempo, "breath", 2, 200)
        self.assertEqual(len(phrase_budget(wind, tempo, "bow", 2, 200)["groups"]), 2)
        wind["notes"][1]["onset"] = "4/1"
        self.assertEqual(len(phrase_budget(wind, tempo, "breath", 2, 200)["groups"]), 2)

    def test_swara_and_cycle(self):
        from studio.commission import evaluate
        from studio.critique import suggestion

        with TemporaryDirectory() as tmp, Project(tmp, "R", owner("R"), True) as p:
            b = propose(p, p.head, "a", dict(REQUEST, tradition="mixed", bars=4))
            r = commission(p, b, "b", 0, draft=True)
            score = document(p, r, "score")
            theme = document(p, r, "theme")
            veena = next(t for t in score["parts"] if t["id"] == "Veena")
            veena["notes"][0]["swara"] = "wrong"
            self.assertRaises(ValueError, evaluate, score, theme)
            self.assertRaises(
                ValueError, evaluate, dict(document(p, r, "score"), tala={}), theme
            )
            self.assertRaises(ValueError, suggestion, p, r, "Tabla", 1, 4, "shorter")
            change = suggestion(p, r, "Bass", 1, 2, "shorter")["proposal"]
            changed = feedback(p, r, "c", change)
            bass = document(p, changed, "Bass")["notes"][0]
            from fractions import Fraction as F

            self.assertEqual(F(bass["points"][-1]["at"]), F(bass["duration"]) / 2)
            self.assertEqual(bass["technique"], "staccato")
