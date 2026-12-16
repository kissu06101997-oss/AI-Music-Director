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


class Planning(unittest.TestCase):
    def test_pair(self):
        from studio.cine_plan import PROFILES, alternatives, brief

        for k in PROFILES:
            q = {"schema": "cinema/1.0", "text": k, "style": k, "seed": 71}
            a, b = alternatives(brief(q))
            self.assertNotEqual(a["style"]["melody"], b["style"]["melody"])
            self.assertNotEqual(a["style"]["rhythm"], b["style"]["rhythm"])
            self.assertEqual(a, alternatives(brief(q))[0])
        self.assertEqual(
            brief(
                {
                    "schema": "cinema/1.0",
                    "text": "Telugu mass hero at 145 bpm",
                    "seed": 7,
                }
            )["bpm"],
            145,
        )
        for data in (
            dict(q, text="clone melody"),
            dict(q, text="  "),
            dict(q, shell="ls"),
            dict(q, style="unverified"),
        ):
            self.assertRaises(ValueError, brief, data)


def grid_cases():
    from fractions import Fraction as F

    from studio.cine_score import groove
    from studio.performance import compile_score
    from studio.score import measures, ratio, validate
    from studio.timing import musical

    rows = []
    for case in range(48):
        s = blank()
        m = 3 + case % 3
        s.update(
            bars=2,
            meters=[
                {"beat": "0/1", "numerator": m, "denominator": 4},
                {"beat": ratio(m), "numerator": 4, "denominator": 4},
            ],
            tempo=[
                {"beat": "0/1", "bpm": ratio(82 + case)},
                {"beat": ratio(m), "bpm": ratio(133 - case)},
            ],
        )
        for step in (2, 3):
            line = part("Player" + str(step))
            for j, (_, at, end, _) in enumerate(measures(s)):
                for k, x in enumerate(groove(end - at, step * 2, case % 2)):
                    t = at + x
                    exact = (
                        min(t, m) * 60 / (82 + case)
                        + max(t - m, F(0)) * 60 / (133 - case)
                    ) * 48000
                    assert abs(musical(t, s["tempo"]) - exact) <= F(1, 2)
                    line["notes"].append(
                        note(f"N{step}_{j}_{k}", t, F(1, 4), 60 + case % 7, j + 1)
                    )
            s["parts"].append(line)
        a = compile_score(validate(s))
        assert a == compile_score(validate(s))
        rows.append(fingerprint([s, a]))
    return rows


class Grooves(unittest.TestCase):
    def test_maps(self):
        self.assertEqual(len(set(grid_cases())), 48)


class Players(unittest.TestCase):
    def test_every_binding(self):
        from studio.cine_voices import registry

        for k, c in registry().items():
            s = blank()
            r = seat("S01", k, c["role"], c)
            line = dict(part("S01"), instrument=k)
            a, b = c["range"]
            for tech in c["techniques"]:
                n = note("test", pitch=a)
                e = contact(n, r, c, tech, c["effectors"][0], 170)
                for pitch in [a, b]:
                    line["notes"] = [dict(n, sounding=pitch)]
                    for rate in (44100, 48000):
                        self.assertEqual(
                            compile_line(s, line, r, c, [e], rate)[0]["end"], rate // 2
                        )
                for pitch in [a - 1, b + 1]:
                    line["notes"] = [dict(n, sounding=pitch)]
                    self.assertRaisesRegex(
                        ValueError, "range", compile_line, s, line, r, c, [e]
                    )
                line["notes"] = [n, n]
                self.assertRaisesRegex(
                    ValueError, "capacity", compile_line, s, line, r, c, [e, e]
                )

                line["notes"] = [n]
                self.assertRaisesRegex(
                    ValueError,
                    "technique",
                    compile_line,
                    s,
                    line,
                    r,
                    c,
                    [dict(e, gesture="missing")],
                )


class Draft(unittest.TestCase):
    def test_draft_and_edit(self):
        from pathlib import Path
        from tempfile import TemporaryDirectory

        from studio.cinema import commission, reopen, revise
        from studio.commission import check_render
        from studio.store import Project, owner

        with (
            TemporaryDirectory() as tmp,
            Project(Path(tmp), "Sample", owner("Sample"), True) as p,
        ):
            start = p.head
            req = {
                "schema": "cinema/1.0",
                "text": "mass",
                "bars": 8,
                "seed": 5,
                "instruments": ["Kick", "Sub"],
            }
            self.assertRaises(
                PermissionError,
                commission,
                p,
                start,
                "blocked",
                req,
                0,
                revoked={"Sub"},
            )
            self.assertRaises(
                PermissionError, commission, p, start, "sources", req, 0, [{}]
            )
            base = commission(p, start, "author", req, 0)
            for i in range(100):
                self.assertEqual(commission(p, start, "author", req, 0), base)
            old = reopen(p, base)[1]
            self.assertRaises(PermissionError, p.archive, base)
            self.assertFalse(list(p.path.glob("*.zip")))
            self.assertRaises(ValueError, check_render, p, base, old)
            self.assertRaises(
                ValueError, revise, p, base, "wrong", "S90", 2, 2, -6, "reduce"
            )
            new = revise(p, base, "edit", "S02", 2, 2, -6, "reduce")
            after = reopen(p, new)[1]
            self.assertEqual(old["parts"][0], after["parts"][0])
            self.assertNotEqual(old["parts"][1], after["parts"][1])
            self.assertRaises(PermissionError, reopen, p, new, {"Sub"})
            self.assertRaises(
                PermissionError,
                revise,
                p,
                base,
                "edit",
                "S02",
                2,
                2,
                -6,
                "reduce",
                revoked={"Sub"},
            )
            self.assertEqual(reopen(p, p.restore(new, base))[1], old)


class Review(unittest.TestCase):
    def test_expired_source_and_seek(self):
        from studio.cine_data import check_sources
        from studio.cine_replay import seek

        self.assertRaises(
            PermissionError, check_sources, [{"id": "Ref", "digest": "dead"}], {"dead"}
        )
        start = {"frame": 20, "seq": 1, "note": "S01N0", "kind": "apply"}
        end = dict(start, frame=35, seq=2, kind="release")
        self.assertEqual(seek([start, end], 27)["active"], {"S01N0": start})
        self.assertFalse(seek([start, end], 35)["active"])
        self.assertFalse(seek([start, end], 10)["active"])
        self.assertRaises(ValueError, seek, [end], 35)

    def test_chenda_fill_and_motif(self):
        from studio.cine_plan import alternatives, brief
        from studio.cine_score import allocate, compile_ensemble, timeline, write_line
        from studio.cine_voices import registry

        caps = registry()
        req = {
            "text": "panorama",
            "schema": "cinema/1.0",
            "seed": 724,
            "bars": 16,
            "instruments": ["Chenda", "Trumpet", "Veena"],
        }
        plan = alternatives(brief(req))[0]
        rows = allocate(plan, caps)
        output = [write_line(plan, r, caps[r["instrument"]]) for r in rows]
        s = dict(timeline(plan), parts=[v["line"] for v in output])
        events = compile_ensemble(
            s,
            rows,
            caps,
            {r["seat"]: v["contacts"] for r, v in zip(rows, output, strict=True)},
        )
        self.assertEqual(len(events["S01"]), 96)
        self.assertNotEqual(events["S02"][0]["pitch"], events["S02"][2]["pitch"])
