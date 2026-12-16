import subprocess
import sys
import time

from studio.jobs import Queue, scope, spec
from tests.test_store import Base


class Jobs(Base):
    def test_graph(self):
        q = Queue(self.p)
        base = self.p.head
        self.assertRaises(
            ValueError, q.submit, base, [spec("a", ["b"]), spec("b", ["a"])]
        )
        self.assertFalse(q.jobs())
        for _ in range(101):
            q.submit(base, [spec("b", ["a"]), spec("a")])
        self.assertEqual(q.run()["b"]["state"], "done")
        self.assertEqual(
            [e["correlation"] for e in self.p.events(kind="job.done")], ["a", "b"]
        )
        self.assertRaises(ValueError, q.submit, base, [spec("a", timeout=5)])

    def test_cancel(self):
        q = Queue(self.p)
        q.submit(self.p.head, [spec("a"), spec("b", ["a"])])
        lease = q.claim()
        q.cancel("a")
        self.assertRaises(ValueError, q.finish, lease, None)
        self.assertEqual(q.run()["b"]["state"], "failed")

    def test_approval(self):
        q = Queue(self.p)
        a = spec("a", approval=True)
        q.submit(self.p.head, [a])
        self.assertIsNone(q.claim())
        self.p.approve(self.p.head, scope(a))
        self.assertEqual(q.run()["a"]["state"], "done")

    def test_retry(self):
        q = Queue(self.p)
        q.submit(self.p.head, [spec("a")])
        for i in range(3):
            q.finish(q.claim(), None)
        self.assertIsNone(q.claim())
        self.assertEqual(q.jobs()["a"]["state"], "failed")

    def test_worker_death(self):
        q = Queue(self.p)
        q.submit(self.p.head, [spec("a", timeout=0.25)])
        script = """import sys,time
from studio.store import Project,owner
from studio.jobs import Queue
p=Project(sys.argv[1],"p",owner("p"))
assert Queue(p).claim()
print("leased",flush=True)
time.sleep(10)
"""
        with subprocess.Popen(
            [sys.executable, "-c", script, str(self.root)], stdout=subprocess.PIPE
        ) as worker:
            self.assertEqual(worker.stdout.readline().strip(), b"leased")
            worker.kill()
        time.sleep(0.3)
        result = q.run()["a"]
        self.assertEqual((result["attempt"], result["state"]), (2, "done"))
