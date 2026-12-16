import io
import json
import shutil
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from studio.cli import main


class Console(unittest.TestCase):
    def test_music_cli(self):
        with tempfile.TemporaryDirectory() as folder:

            def call(command, code=0):
                with redirect_stdout(io.StringIO()) as out:
                    self.assertEqual(main(["--root", folder, *command.split()]), code)
                return json.loads(out.getvalue())

            base = call("project create p")["head"]
            rev = call("score create p --base " + base)
            self.assertTrue(call("score validate p")["valid"])
            self.assertIn("carnatic", call("tradition list"))
            self.assertEqual(call("tradition inspect tabla")["id"], "tabla")
            self.assertTrue(call("performance compile p")["semantic"])
            self.assertTrue(call("score roundtrip p")["xml"])
            rev = call("score revise p Cello 1 1 accent --base " + rev)
            self.assertEqual(
                call("patch dry-run p Cello")["report"]["unsupported"], ["accent"]
            )
            self.assertTrue(call("patch dry-run p Cello --patch extended")["actions"])
            root = Path(folder) / "p"
            for k in ["musicxml", "midi"]:
                cmd = "score export-" + k + " p example." + k
                self.assertTrue(call(cmd, 2)["errors"])
                file = call(cmd + " --accept-loss")["file"]
                shutil.copy(root / "exports" / file, root / "inbox" / file)
            self.assertTrue(call("score inspect-midi p example.midi")["projection"])
            rev = call(
                "score import-musicxml p example.musicxml --accept-loss --base " + rev
            )["revision"]
            score = call("score inspect p")
            (root / "inbox" / "s.json").write_text(json.dumps(score))
            call("score import-json p s.json --base " + rev)
            self.assertTrue(call("events list p --kind midi.exported"))
