import platform
import tempfile
import time
import unittest
from pathlib import Path
from types import SimpleNamespace

from studio.audio_contracts import DEFS
from studio.contracts import check, decode, encode, make
from studio.inventory import discover, relink, sha
from studio.twin import Transport, initial, pose, present

H = "a" * 64


def fixture(s):
    if "enum" in s:
        return s["enum"][0]
    if "const" in s:
        return s["const"]
    if "anyOf" in s:
        return fixture(s["anyOf"][0])
    if s["type"] == "array":
        return [fixture(s["items"]) for _ in range(s["minItems"])]
    if "properties" in s:
        return {k: fixture(v) for k, v in s["properties"].items()}
    if s["type"] == "object":
        return {"a": fixture(s["additionalProperties"])}
    if s["type"] == "integer":
        return max(0, s["minimum"])
    if s["type"] == "boolean":
        return False
    return H if s.get("maxLength") == 64 else "0" if "pattern" in s else "a"


def batch(i):
    action = {
        "offset": i,
        "ordinal": i,
        "note": "n",
        "voice": 0,
        "kind": ["on", "cc64", "off", "cc64"][i],
        "value": [80, 127, 0, 0][i],
        "technique": "normal",
        "intended": str(i),
        "outcome": "applied",
    }
    return make(
        "performanceBatch",
        score=H,
        performance=H,
        instance="a",
        rate=48000,
        epoch=0,
        frame="0",
        job="J",
        event="E",
        actions=[action],
    )


class ContractTests(unittest.TestCase):
    def test_closed_and_migration(self):
        for name, schema in DEFS.items():
            x = fixture(schema)
            if name == "instrumentBinding":
                x["rights"] = dict.fromkeys(
                    ["samples", "instrument", "state", "preset", "visuals"], H
                )
            if name == "rigMap":
                x["controls"]["a"]["curve"][1].update(input=1, output=20)
            if name == "patchMap":
                x["layers"][0]["high"] = 127
            if name == "renderReceipt":
                x["end"] = "1"
            old = encode(dict(x, schema=name + "/0.9"))
            self.assertEqual(encode(decode(name, old)), encode(check(name, x)))
            for bad in [
                dict(x, schema=name + "/2.0"),
                dict(x, extra=True),
                {k: v for k, v in x.items() if k != "schema"},
            ]:
                with self.assertRaises(ValueError):
                    check(name, bad)
            if name == "rigMap":
                self.assertEqual(pose(x, "a", 1), ("a", 20))
                x["targets"] = ["b"]
                with self.assertRaises(ValueError):
                    check(name, x)

    def test_replay(self):
        start = initial("a", H, "rev", H)
        t = Transport(start, H, H, 48000)
        b = list(map(batch, range(4)))
        t.paused = True
        t.apply(b[0])
        self.assertEqual(t.state, start)
        t.paused = False
        with self.assertRaises(ValueError):
            t.apply(b[1])
        for a in b[:3]:
            t.apply(a)
        snap = t.state.copy()
        self.assertFalse(snap["voices"]["n"]["down"])
        t.disconnect()
        self.assertFalse(t.state["voices"])
        t.seek(start, b, 2)
        t.apply(b[3])
        self.assertTrue(t.state["voices"])
        t.apply(dict(b[3], epoch=1))
        self.assertFalse(t.state["voices"])
        self.assertEqual(present(0, 0, 1_000_000_000, 48000, 256), 47744)

    def test_discovery(self):
        with tempfile.TemporaryDirectory() as root:
            file = Path(root, "preset")
            file.write_bytes(b"original")
            key = sha(file)
            args = {
                "p": SimpleNamespace(need=lambda cap: None),
                "root": root,
                "files": {"preset": key},
                "rights": {"preset": {"render": "allowed", "expires": time.time() + 5}},
                "platforms": [platform.system() + "/" + platform.machine()],
                "features": set(),
                "required": set(),
                "smoke": set(),
                "quarantine": set(),
            }
            found = discover(**args)
            self.assertEqual(found["status"], "Unverified")
            args["smoke"].add(found["key"])
            for state, kwargs in [
                ("Available", {}),
                ("Quarantined", {"quarantine": {key}}),
                ("Restricted", {"rights": {}}),
                ("Unsupported", {"required": {"accent"}}),
                ("Incompatible", {"platforms": []}),
            ]:
                self.assertEqual(discover(**{**args, **kwargs})["status"], state)
            file.write_bytes(b"stale")
            self.assertEqual(discover(**args)["status"], "Unverified")
            with self.assertRaises(ValueError):
                relink(root, "../preset", key)
            file.unlink()
            self.assertEqual(discover(**args)["status"], "Missing")
