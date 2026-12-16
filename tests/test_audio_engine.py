import struct
import unittest
from fractions import Fraction as F
from pathlib import Path
from tempfile import TemporaryDirectory

from studio.build_audio import compile_native
from studio.render import (
    acknowledgements,
    broadcast,
    compile_part,
    execute,
    graph_delays,
    print_part,
    profile,
    sum_plan,
)
from studio.score import blank, fingerprint, note, part
from studio.store import Project, owner
from studio.timing import musical


def synth():
    s = blank()
    s["parts"] = [
        dict(
            part("Synth"),
            notes=[
                note(
                    "A",
                    F(1, 7),
                    2,
                    69,
                    points=[
                        {"control": "cc1", "value": 20, "at": "0/1"},
                        {"control": "cc1", "value": 120, "at": "2/1"},
                    ],
                )
            ],
        )
    ]
    return s


class EngineTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.folder = TemporaryDirectory()
        cls.root = Path(cls.folder.name)
        cls.binary = compile_native(cls.root)["binary"]

    @classmethod
    def tearDownClass(cls):
        cls.folder.cleanup()

    def test_impulses(self):
        with Project(self.root, "Impulse", owner("Impulse"), True) as p:
            self.assertEqual(
                graph_delays({"a": (0, []), "b": (137, []), "mix": (0, ["a", "b"])})[1][
                    "mix"
                ],
                {"a": 137, "b": 0},
            )
            with self.assertRaises(ValueError):
                graph_delays({"a": (1, ["a"])})
            for rate in (44100, 48000):
                folder = p.path / str(rate)
                folder.mkdir()
                inputs = []
                for delay in (0, 137):
                    path = folder / str(delay)
                    path.write_bytes(
                        bytes(8 * (delay + 253))
                        + struct.pack("<ff", 0.25, 0)
                        + bytes(8 * (rate * 3 - 254))
                    )
                    inputs.append((path, delay))
                qc = execute(
                    p,
                    self.root,
                    folder,
                    sum_plan(rate, rate * 3),
                    "J",
                    lambda: False,
                    inputs,
                )
                self.assertEqual(qc["peak"], 0.5)
                self.assertEqual(
                    struct.unpack_from(
                        "<ff", (folder / "audio.raw").read_bytes(), 253 * 8
                    ),
                    (0.5, 0),
                )

    def test_blocks(self):
        with Project(self.root, "Synth", owner("Synth"), True) as p:
            s = synth()
            part = s["parts"][0]
            for rate in (44100, 48000):
                plan = compile_part(s, part, rate, profile("Synth"), self.binary)
                out = []
                for i in range(2):
                    stage = p.path / f"run{rate}{i}"
                    qc = print_part(
                        p, self.root, None, stage, s, part, plan, "J", lambda: False
                    )
                    out.append(qc["pcm"])
                    ack = acknowledgements(stage, plan, fingerprint(s), "J", "E")
                    self.assertEqual(sum(len(b["actions"]) for b in ack), 4)
                    self.assertEqual(
                        int(ack[0]["frame"]) + ack[0]["actions"][0]["offset"],
                        musical(F(1, 7), s["tempo"], rate),
                    )
                    self.assertGreater(plan["maxSMFTickError"], 0)
                    broadcast(stage / "audio.raw", stage / "audio.wav", rate, "test")
                self.assertEqual(out[0], out[1])
            with self.assertRaises(ValueError):
                compile_part(s, part, 48000, profile("Tabla"), self.binary)
