import io
import json
import tempfile
import unittest
import zipfile
from contextlib import redirect_stdout
from pathlib import Path

from studio.cli import main


class CLI(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def call(self, args):
        with redirect_stdout(io.StringIO()) as out:
            self.assertEqual(main(["--root", str(self.root), *args.split()]), 0)
        return json.loads(out.getvalue())

    def test_demo(self):
        report = self.call("demo p")
        self.assertEqual(report["changed"], ["cello"])
        self.assertEqual(len(report["outputs"]), 3)
        path = self.call("project archive p --base " + report["head"])
        with zipfile.ZipFile(self.root / "p" / path) as z:
            self.assertIsNone(z.testzip())
            z.extractall(self.root / "backup" / "p")
        from studio.store import Project, owner

        with Project(self.root / "backup", "p", owner("p")) as restored:
            self.assertEqual(restored.validate()["head"], report["head"])

    def test_cli(self):
        self.assertTrue(self.call("doctor")["offline"])
        h = self.call("project create p")["head"]
        self.assertEqual(self.call("project list"), ["p"])
        self.assertEqual(self.call("project open p"), self.call("project inspect p"))
        (self.root / "p" / "inbox" / "data").write_bytes(b"test")
        key = self.call("asset register p data --authorized --base " + h)
        self.assertEqual(
            self.call("asset list p")[key]["rights"]["commercial"], "unknown"
        )
        r = self.call("project validate p")["head"]
        self.call("job submit p a --review --base " + r)
        self.call("job approve p a --base " + r)
        self.call("job run p")
        self.assertIn("a", self.call("job list p"))
        self.assertEqual(self.call("job status p a")["state"], "done")
        self.assertTrue(self.call("events list p --kind job.done"))
        self.assertEqual(len(self.call("revision list p")), 2)
        self.assertFalse(self.call("revision inspect p " + h)["assets"])
        self.call("revision restore p " + h + " --base " + r)

    def test_secret(self):
        with self.assertLogs("studio") as logs:
            self.assertEqual(
                main(["--root", str(self.root), "project", "open", "../SECRET"]), 2
            )
        self.assertNotIn("SECRET", str(logs.output))
