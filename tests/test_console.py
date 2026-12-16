import unittest

from studio.console import routing, template


class Desk(unittest.TestCase):
    def test_routing(self):
        for key, value in [
            ("target", "Premaster"),
            ("trigger", "Bed"),
            ("depth", 1.1),
            ("schema", "console/2"),
        ]:
            g = template({"mix": {"frames": 100}, "parts": {"Piano": {}, "Bass": {}}})
            routing(g, ["Piano", "Bass"], 100)
            self.assertRaises(
                ValueError, routing, dict(g, **{key: value}), ["Piano", "Bass"], 100
            )
            g["tracks"]["Bass"]["gain"][1][0] = 0
            self.assertRaises(ValueError, routing, g, ["Piano", "Bass"], 100)


class BusPrint(unittest.TestCase):
    def test_native(self):
        import struct
        from pathlib import Path
        from tempfile import TemporaryDirectory

        from studio.audio_service import store_file
        from studio.build_audio import compile_native
        from studio.console import mix
        from studio.inventory import sha
        from studio.render import broadcast
        from studio.store import Project, owner

        with TemporaryDirectory() as tmp, Project(tmp, "Bus", owner("Bus"), True) as p:
            root = Path(tmp)
            compile_native(root, "console")
            raw = root / "tone"
            frames = 192000
            raw.write_bytes(
                struct.pack("<ff", 0.08, -0.02) * 24000 + bytes(8 * (frames - 24000))
            )
            path = root / "tone.wav"
            broadcast(raw, path, 48000, "fixture")
            h = store_file(p, path)
            m = {
                "mix": {"frames": frames},
                "parts": {k: {"qc": {"pcm": sha(raw)}} for k in ("Bass", "Piano")},
                "receipt": {"stems": {"Piano": h, "Bass": h}},
            }
            g = template(m)
            results = []
            for i in range(3):
                stage = root / str(i)
                stage.mkdir()
                if i == 2:
                    g["depth"] = 0
                results.append(mix(p, m, g, stage, root, "test"))
            self.assertLess(results[0]["residualPeakDB"], -90)
            self.assertGreater(results[0]["maxReduction"], 0)
            self.assertEqual(results[0]["pcm"], results[1]["pcm"])
            self.assertNotEqual(results[1]["pcm"]["Bed"], results[2]["pcm"]["Bed"])
