import json
import os
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from studio.contracts import encode
from studio.music_service import save_music
from studio.score import blank, note, part
from studio.store import Project, owner
from studio.workers import piano


def study():
    s = blank()
    s["bars"] = 2
    s["parts"] = [
        dict(
            part("Piano"),
            notes=[
                note("soft", 0, 2, 69, velocity=48),
                note(
                    "loud",
                    4,
                    2,
                    69,
                    2,
                    velocity=96,
                    points=[
                        {"control": "cc64", "at": "0/1", "value": 127},
                        {"control": "cc64", "at": "3/1", "value": 0},
                    ],
                ),
            ],
        )
    ]
    return s


def experiment(root, lab):
    s = study()
    with Project(root, "Upright", owner("Upright"), True) as p:
        rev = save_music(p, p.head, s)
    with Project(root, "Upright", owner("Upright")) as p:
        state = json.loads(
            (p.blobs / p.snapshot(rev)["artifacts"]["music"]).read_text()
        )
        assert encode(state) == encode(s)
        result = []
        for rate in [44100, 48000]:
            for i in range(4):
                value = json.loads(encode(state))
                if i == 3:
                    value["parts"][0]["notes"][1]["points"] = []
                with TemporaryDirectory(dir=root) as stage:
                    row = piano(p, lab, value, Path(stage), rate, "R08")
                    result.append({"rate": rate, "pedal": i != 3, **row})
            assert (
                len({r["pcm"] for r in result[-4:-1]}) == 1
                and result[-1]["pcm"] != result[-2]["pcm"]
            )
        return result


class PianoTests(unittest.TestCase):
    def test_missing_bank(self):
        with (
            TemporaryDirectory() as root,
            Project(root, "Missing", owner("Missing"), True) as p,
        ):
            base = p.head
            with self.assertRaises((OSError, ValueError)):
                piano(p, Path(root), study(), Path(root), 48000, "J")
            self.assertEqual(p.head, base)


if __name__ == "__main__":
    if os.name != "nt":
        raise SystemExit("Windows lab only")
    with TemporaryDirectory() as folder:
        print(json.dumps(experiment(folder, Path(".local/lab5").resolve()), indent=2))
