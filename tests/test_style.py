import random
import unittest

from studio.director import interpret
from studio.score import blank, note, part, validate
from studio.style import research, screen

from .test_director import REQUEST


def fixture(pitches):
    s = blank()
    s["bars"] = 3
    v = part("Violin")
    s["parts"] = [v]
    for i, x in enumerate(pitches):
        v["notes"].append(note("N" + str(i), i, 1, x, 1 + i // 4))
    return validate(s)


def source(pitches):
    return {
        "id": "Study",
        "permission": "owned",
        "subject": "composer",
        "observed": "2026-12-16",
        "pitches": pitches,
        "ticks": [480, 960] * 4,
        "velocities": [77] * 8,
        "bpm": 92,
        "instruments": ["Violin"],
    }


def evidence():
    rng = random.Random(2006)
    chosen = [rng.randrange(48, 66) for _ in range(8)]
    style = research(interpret(REQUEST), [source(chosen)])
    checks = []
    for i in range(30):
        line = (
            [x + i + 1 for x in chosen]
            if i < 10
            else [rng.randrange(48, 78) for _ in chosen]
        )
        checks.append(screen(fixture([61, 65] + line + [72]), style))
    return {
        "seed": 2006,
        "source": style["sources"][0]["digest"],
        "trials": checks,
        "hits": sum(bool(c["matches"]) for c in checks[:10]),
        "falseFlags": sum(bool(c["matches"]) for c in checks[10:]),
    }


class Research(unittest.TestCase):
    def test_quotes(self):
        e = evidence()
        self.assertEqual((e["hits"], e["falseFlags"]), (10, 0))
        self.assertFalse(e["trials"][0]["matches"][0]["rhythmMatch"])

    def test_permission(self):
        self.assertRaises(
            ValueError,
            research,
            interpret(REQUEST),
            [dict(source([60] * 8), permission="unknown")],
        )
