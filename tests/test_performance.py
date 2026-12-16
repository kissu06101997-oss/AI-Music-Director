import unittest

from studio.performance import bind, cleanup, compile_score
from studio.score import CompatibilityError, fingerprint, note
from studio.smf import export_midi, import_midi
from tests.test_music import simple


class Performance(unittest.TestCase):
    def test_dense_serialized_events(self):
        from tests.stress import audit, stress

        x = stress(13)
        plan = compile_score(x)
        raw, _ = export_midi(x)
        parsed, _ = import_midi(raw)
        self.assertEqual(plan["tracks"], parsed["tracks"][1:])
        self.assertEqual(audit(x, {**plan, "tracks": parsed["tracks"][1:]}), 180)

    def test_smf(self):
        x = simple()
        data, _ = export_midi(x)
        self.assertEqual(data[:14], bytes.fromhex("4d546864000000060001000203c0"))
        self.assertEqual(
            import_midi(data)[0]["tracks"][1]["events"],
            compile_score(x)["tracks"][0]["events"],
        )
        for bad in [
            data[:-1],
            data + b"?",
            data[1:],
            b"",
            data.replace(b"MTrk", b"none"),
        ]:
            self.assertRaises(CompatibilityError, import_midi, bad)

    def test_cleanup(self):
        x = simple()
        self.assertRaises(CompatibilityError, compile_score, x, lambda: True)
        self.assertIn(["cc", 2, 123, 0], cleanup([1, 2]))
        x["parts"][0]["notes"][0]["points"] = [
            {"control": "cc64", "at": "0/1", "value": 127}
        ]
        self.assertRaises(CompatibilityError, compile_score, x)

    def test_exhaustion(self):
        x = simple()
        x["parts"][0]["notes"] = [note("N" + str(i), voice=str(i)) for i in range(16)]
        with self.assertRaises(CompatibilityError) as ex:
            compile_score(x)
        self.assertIn("exhaustion", ex.exception.report["errors"][0])

    def test_swap(self):
        x = simple()
        x["parts"][0]["notes"][0]["technique"] = "legato"
        before = fingerprint(x)
        for name, mapping in [("a", {"legato": "mock-slide"}), ("b", {})]:
            result = bind(
                x, "violin", {"id": name, "instrument": "violin", "actions": mapping}
            )
            self.assertEqual(
                result["report"]["unsupported"], [] if mapping else ["legato"]
            )
            self.assertEqual(result["score"], before)
            self.assertEqual(fingerprint(x), before)
