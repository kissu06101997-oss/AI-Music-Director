import os
from unittest.mock import patch

from studio.contracts import check
from studio.jobs import Queue, spec
from studio.store import Grant, Project, owner
from tests.test_contracts import fixtures
from tests.test_store import Base


class Recovery(Base):
    def test_scoped_edit_and_replay(self):
        base = self.p.head
        g = Grant(
            "player",
            "p",
            frozenset({"READ_PROJECT", "WRITE_SCORE"}),
            owner("p").expires,
            revision=base,
            artifacts=frozenset({"cello"}),
        )
        with Project(self.root, "p", g) as player:
            self.assertRaises(
                PermissionError, player.save, base, {"tabla": fixtures["performance"]}
            )
            self.assertRaises(PermissionError, Queue(player).submit, base, [spec("x")])
            edits = {"cello": fixtures["performance"]}
            result = player.save(base, edits, request_id="1")
            for _ in range(100):
                self.assertEqual(player.save(base, edits, request_id="1"), result)
            self.assertRaises(
                ValueError,
                player.save,
                base,
                {"cello": fixtures["part"]},
                request_id="1",
            )
            self.assertRaises(PermissionError, player.save, result, edits)
        self.assertEqual(self.p.validate()["revisions"], 2)

    def test_first_publication(self):
        with patch("os.link", side_effect=OSError):
            self.assertRaises(OSError, Project, self.root, "new", owner("new"), True)
        self.assertFalse((self.root / "new" / "index.sqlite").exists())
        with Project(self.root, "new", owner("new"), True) as p:
            self.assertEqual(p.validate()["events"], 1)
        self.assertRaises(
            FileExistsError, Project, self.root, "new", owner("new"), True
        )

    def test_unauthorized(self):
        g = Grant("a", "p", owner("p").caps, 0)
        self.assertRaises(PermissionError, Project, self.root, "p", g)
        with Project(
            self.root, "p", Grant("a", "p", owner("p").caps, owner("p").expires)
        ) as p:
            self.assertRaises(PermissionError, p.approve, p.head, "test")
            self.assertRaises(
                PermissionError,
                p.register,
                p.head,
                "file",
                dict(fixtures["rights"], projectUse=False),
            )
        self.assertEqual(self.p.validate()["events"], 1)

    def test_offline(self):
        with patch("socket.socket.connect", side_effect=AssertionError) as network:
            q = Queue(self.p)
            q.submit(self.p.head, [spec("https://example.invalid/")])
            q.run()
            network.assert_not_called()

    def test_link(self):
        source = self.root / "outside"
        source.write_bytes(b"hello")
        os.link(source, self.p.path / "inbox" / "file")
        self.assertRaises(
            PermissionError, self.p.register, self.p.head, "file", fixtures["rights"]
        )

    def test_event_collision(self):
        p = self.p
        with self.assertRaises(ValueError), p.tx():
            p._emit("error", "x", {"code": "test"}, event_id="a")
            p._emit("error", "x", {"code": "other"}, event_id="a")
        self.assertEqual(p.validate()["events"], 1)

    def test_stale_result(self):
        p = self.p
        q = Queue(p)
        q.submit(p.head, [spec("stale")])
        lease = q.claim()
        p.save(p.head, {}, title="new")
        q.finish(lease, q.execute(lease))
        self.assertEqual(q.jobs()["stale"]["state"], "failed")
        self.assertFalse(list(p.events(kind="job.done")))

    def test_nested(self):
        self.assertRaises(
            ValueError,
            check,
            "cueSheet",
            dict(fixtures["cueSheet"], cues=[dict(fixtures["cue"], end=0)]),
        )
        self.assertRaises(
            ValueError, check, "tempoMap", dict(fixtures["tempoMap"], changes=[])
        )
