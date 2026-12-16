import unittest
from dataclasses import replace
from tempfile import TemporaryDirectory

from studio.director import (
    Task,
    approved,
    document,
    interpret,
    plan_scope,
    propose,
    run_tasks,
)
from studio.jobs import Queue
from studio.store import Project, owner

REQUEST = {
    "schema": "brief/1.0",
    "request": "cinematic mixed sorrow to hope",
    "seed": 15,
}


class Direction(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.p = Project(temp.name, "D", owner("D"), True)
        self.addCleanup(self.p.close)

    def test_plan(self):
        p = self.p
        base = p.head
        r = propose(p, base, "first", REQUEST, "host")
        for _ in range(100):
            self.assertEqual(propose(p, base, "first", REQUEST, "host"), r)
        self.assertEqual(len(list(p.events(kind="direction.completed"))), 3)
        self.assertEqual(len(document(p, r, "assign")), 21)
        self.assertEqual(document(p, r, "brief")["arc"], ["sorrow", "hopeful"])
        self.assertRaises(
            ValueError, propose, p, base, "first", dict(REQUEST, seed=3), "host"
        )
        scope = plan_scope(p, r, 1)
        self.assertRaises(PermissionError, approved, p, r, scope)
        p.approve(r, scope)
        approved(p, r, scope)
        self.assertRaises(PermissionError, approved, p, r, plan_scope(p, r, 0))
        self.assertEqual(p.validate()["head"], r)

    def test_closed(self):
        for opts in (
            {"schema": "brief/2"},
            {"shell": "run"},
            {"request": "Indian"},
            {"tradition": "regional"},
            {"seed": False},
        ):
            self.assertRaises(ValueError, interpret, dict(REQUEST, **opts))
        p = self.p
        p.grant = replace(p.grant, caps=frozenset(["READ_PROJECT"]))
        self.assertRaises(PermissionError, propose, p, p.head, "first", REQUEST)

    def test_recovery(self):
        p = self.p
        self.assertRaises(
            ValueError,
            run_tasks,
            p,
            p.head,
            "cycle",
            "a",
            {"a": Task(1, ("a",), lambda: 0)},
        )
        self.assertRaises(
            ValueError,
            run_tasks,
            p,
            p.head,
            "fail",
            "a",
            {"a": Task(1, (), lambda: int("oops"))},
        )
        self.assertEqual(next(iter(Queue(p).jobs().values()))["state"], "cancelled")
        self.assertNotIn("oops", str(list(p.events())))
