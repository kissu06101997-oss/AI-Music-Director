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

    def test_publish_reopen_and_guards(self):
        from dataclasses import replace
        from unittest.mock import patch

        from studio import audio_service
        from studio.audio_service import (
            cancel,
            export,
            inventory,
            jobs,
            receipt,
            recover,
            render,
        )
        from studio.music_service import load, save_music

        with Project(self.root, "Print", owner("Print"), True) as p:
            base = save_music(p, p.head, synth())
            delegate = audio_service.print_part

            def abort(*args):
                cancel(p, jobs(p)[-1]["id"])
                return delegate(*args)

            with (
                patch.object(audio_service, "print_part", side_effect=abort),
                self.assertRaises(InterruptedError),
            ):
                render(p, base, build=self.root)
            self.assertEqual(jobs(p)[-1]["status"], "cancelled")
            with (
                patch.object(
                    audio_service, "broadcast", side_effect=OSError("disk full")
                ),
                self.assertRaises(OSError),
            ):
                render(p, base, build=self.root)
            self.assertEqual(p.head, base)
            self.assertFalse(list(p.events(kind="job.done")))
            rev = render(p, base, build=self.root)
            first = receipt(p)["mix"]["pcm"]
        with Project(self.root, "Print", owner("Print")) as p:
            self.assertEqual(p.head, rev)
            self.assertEqual(inventory(p, self.root)["Synth"]["status"], "Available")
            render(p, rev, bright=["Synth"], build=self.root)
            self.assertNotEqual(receipt(p)["mix"]["pcm"], first)
            self.assertEqual(load(p, p.head), synth())
            p.db.execute(
                "INSERT INTO audio_jobs VALUES('old',?,'running',0,1)", (p.head,)
            )
            self.assertEqual(recover(p), 1)
            p.restore(p.head, rev)
            self.assertEqual(receipt(p)["mix"]["pcm"], first)
            p.grant = replace(
                p.grant, caps=p.grant.caps - {"EXPORT_FILES", "CONTROL_PLUGINS"}
            )
            with self.assertRaises(PermissionError):
                export(p, p.head)
            with self.assertRaises(PermissionError):
                render(p, p.head, build=self.root)
            self.assertFalse((p.path / "exports").exists())

    def test_bad_audio_no_publication(self):
        from studio.workers import quarantine, review

        for index, value in enumerate([1.0, float("nan"), float("inf")]):
            name = "Invalid" + str(index)
            with Project(self.root, name, owner(name), True) as p:
                stage = p.path / "bad"
                stage.mkdir()
                bad = stage / "raw"
                bad.write_bytes(struct.pack("<ff", value, 0.0) + bytes(8 * 255))
                with self.assertRaises(RuntimeError):
                    execute(
                        p,
                        self.root,
                        stage,
                        sum_plan(48000, 256),
                        "bad",
                        lambda: False,
                        [(bad, 0)],
                    )
                self.assertIn(self.binary, quarantine(p))
                review(p, self.binary)
                self.assertFalse(quarantine(p))
                self.assertFalse(list(p.events(kind="audio.rendered")))

    def test_approval_bound_to_revision_and_patch(self):
        from studio.inventory import bind_audio
        from studio.music_service import save_music
        from studio.render import rights_for

        with Project(self.root, "Approval", owner("Approval"), True) as p:
            s = synth()
            rev = save_music(p, p.head, s)
            voice = s["parts"][0]
            patch, alt = [profile("Synth", b) for b in (False, True)]
            rights = rights_for("Synth")
            args = (s, voice, patch, self.binary, rights, alt, p)
            with self.assertRaises(PermissionError):
                bind_audio(*args)
            scope = fingerprint(
                [fingerprint(s), voice["id"], patch, alt, self.binary, rights]
            )
            p.approve(rev, scope)
            self.assertEqual(bind_audio(*args)["fallback"], "approved")
            p.restore(rev, rev)
            with self.assertRaises(PermissionError):
                bind_audio(*args)
