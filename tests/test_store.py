import subprocess
import sys
import tempfile
import threading
import time
import unittest
from pathlib import Path

from studio.contracts import digest, encode
from studio.store import CAPS, Grant, Project, child, owner
from tests.test_contracts import fixtures


class Base(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.p = Project(self.root, "p", owner("p"), True)
        self.addCleanup(self.p.close)

    def reopen(self):
        self.p.close()
        self.p = Project(self.root, "p", owner("p"))
        self.addCleanup(self.p.close)


class Store(Base):
    def test_revisions(self):
        p = self.p
        for i in range(100):
            p.save(
                p.head,
                {
                    "a": dict(fixtures["performance"], direction=str(i)),
                    "b": fixtures["part"],
                },
            )
        self.reopen()
        p = self.p
        old = p.history()[1]["id"]
        self.assertEqual(p.compare(old, p.head), ["a"])
        for item in p.history()[1:]:
            rev = p.restore(p.head, item["id"])
            self.assertEqual(p.snapshot(rev), p.snapshot(item["id"]))
        self.assertEqual(p.validate()["revisions"], 201)
        self.assertRaises(ValueError, p.save, old, {})
        self.assertRaises(ValueError, p.approve, old, "release")
        self.assertRaises(
            ValueError, p.save, p.head, {"a": fixtures["score"], "x": {"schema": "bad"}}
        )
        self.assertEqual(p.head, rev)

    def test_crash(self):
        for phase in ["before", "after"]:
            script = """import os,sys
from studio.store import Project,owner
p=Project(sys.argv[1],"p",owner("p"))
if sys.argv[2]=="before":p._emit=lambda *a:os._exit(33)
p.save(p.head,{"cue":{"schema":"cueSheet/1.0","cues":[]}})
os._exit(33)
"""
            self.assertEqual(
                subprocess.run(
                    [sys.executable, "-c", script, str(self.root), phase], check=False
                ).returncode,
                33,
            )
            self.reopen()
            self.assertEqual(
                self.p.validate()["revisions"], 1 if phase == "before" else 2
            )

    def test_rights(self):
        p = self.p
        (p.path / "inbox" / "a").write_bytes(b"zero")
        key = p.register(p.head, "a", fixtures["rights"])
        self.assertEqual(key, p.register(p.head, "a", fixtures["rights"]))
        self.assertRaises(PermissionError, p.archive, p.head)
        file = p.blobs / key
        file.write_bytes(b"one")
        self.assertRaises(ValueError, p.validate)
        file.unlink()
        self.assertRaises(FileNotFoundError, p.validate)

    def test_grants(self):
        for cap in CAPS:
            g = Grant("user", "p", CAPS - {cap}, time.time() + 5)
            self.assertRaises(PermissionError, g.require, "p", cap)
            self.assertRaises(PermissionError, g.require, "q", "READ_PROJECT")
        for name in ["../x", "/root", "a:b", "a\\b", "..", "NUL.txt"]:
            self.assertRaises(ValueError, child, self.root, name)
        p = Project(
            self.root,
            "p",
            Grant("reader", "p", frozenset({"READ_PROJECT"}), time.time() + 20),
        )
        with p:
            for fn, args in [
                (p.approve, (p.head, "x")),
                (p.save, (p.head, {})),
                (p.register, (p.head, "a", {})),
                (p.archive, (p.head,)),
                (p.restore, (p.head,)),
            ]:
                self.assertRaises(PermissionError, fn, *args)
            self.assertEqual(p.validate()["events"], 1)

    def test_events(self):
        p = self.p
        with p.tx():
            for i in range(10000):
                p._emit("job.progress", "stress", {"completed": i}, event_id=str(i))
            p._emit("job.progress", "stress", {"completed": 9999}, event_id="9999")
        a = list(p.events(1))
        b = {e["seq"]: e for e in a[:5000]}
        self.reopen()
        for e in self.p.events(4990, correlation="stress"):
            b[e["seq"]] = e
        self.assertEqual(
            digest(encode(a).encode()), digest(encode(list(b.values())).encode())
        )
        self.assertEqual([int(k) for k in b], list(range(2, 10002)))
        committed = {}
        delivered = {}
        stop = threading.Event()

        def receive(e):
            delivered[e["id"]] = time.perf_counter_ns()
            if len(delivered) == 100:
                stop.set()

        def listen():
            with Project(self.root, "p", owner("p")) as reader:
                reader.subscribe(receive, stop, 10001)

        thread = threading.Thread(target=listen, daemon=True)
        thread.start()
        for i in range(100):
            with self.p.tx():
                event = self.p._emit("job.progress", "benchmark", {"completed": i})
            committed[event["id"]] = time.perf_counter_ns()
            time.sleep(0.003)
        thread.join(5)
        self.assertEqual(delivered.keys(), committed.keys())
        # WAL readers can observe publication just before commit() returns.
        delays = [max(0, delivered[k] - committed[k]) / 1e6 for k in committed]
        self.assertEqual(len(delays), 100)
        print("local p95 ms", sorted(delays)[94])
        self.assertLessEqual(sorted(delays)[94], 100)
