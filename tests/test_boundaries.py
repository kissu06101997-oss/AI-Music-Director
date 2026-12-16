import json
import unittest
from copy import deepcopy

from studio.contracts import encode
from studio.notation import export_xml, import_xml
from studio.score import VALIDATORS, CompatibilityError, validate
from studio.smf import export_midi, import_midi
from tests.corpus import fixture


class Boundaries(unittest.TestCase):
    def test_invariants(self):
        for schema in VALIDATORS.values():
            schema.check_schema(schema.schema)
        for path, value in [
            (("extra",), 0),
            (("tempo", 0, "bpm"), "0/1"),
            (("meters", 0, "denominator"), 3),
            (("meters", 0, "numerator"), 0),
            (("parts", 0, "transpose"), 200),
            (("parts", 0, "notes", 0, "chord"), "solo"),
            (("parts", 0, "notes", 0, "velocity"), 80.0),
            (("parts", 0, "notes", 0, "written", "step"), "H"),
            (("parts", 0, "notes", 1, "id"), "A"),
            (("parts", 0, "notes", 1, "onset"), "0/1"),
        ]:
            x = fixture(1)
            cursor = x
            for segment in path[:-1]:
                cursor = cursor[segment]
            cursor[path[-1]] = value
            self.assertRaises(ValueError, validate, x)

    def test_tradition_retention(self):
        for i in [17, 18, 19, 20]:
            x = fixture(i)
            self.assertEqual(x, validate(json.loads(encode(x))))
            self.assertTrue(export_midi(x)[1]["intentionallyLossy"])
        x = fixture(19)
        x["parts"][0]["notes"][0]["bol"] = "unknown"
        self.assertRaises(ValueError, validate, x)

    def test_external_xml(self):
        # Hand-authored excerpt with an enharmonic spelling, absent IDs and metronome.
        raw = b"""<score-partwise version="4.0"><part-list><score-part id="P1"><part-name>Solo</part-name></score-part></part-list><part id="P1"><measure number="1"><attributes><divisions>2</divisions></attributes><direction><direction-type><metronome><beat-unit>quarter</beat-unit><per-minute>96</per-minute></metronome></direction-type></direction><note><pitch><step>D</step><alter>-1</alter><octave>4</octave></pitch><duration>2</duration><type>quarter</type></note></measure></part></score-partwise>"""
        score, _ = import_xml(raw)
        self.assertEqual(score["tempo"][0]["bpm"], "96/1")
        self.assertEqual(score["parts"][0]["notes"][0]["sounding"], 61)
        self.assertEqual(import_xml(export_xml(score)[0])[0], score)
        for data in [
            raw.replace(b"96", b"1e9999999"),
            raw.replace(b"<note>", b'<note color="red">'),
            raw.replace(b"<pitch>", b"<grace/><pitch>"),
        ]:
            self.assertRaises(CompatibilityError, import_xml, data)

    def test_midi_external(self):
        # Hand-encoded name-free track with running status and note-on velocity zero.
        data = bytes.fromhex(
            "4d546864000000060001000100604d54726b0000000b00903c40603c0000ff2f00"
        )
        self.assertEqual(
            import_midi(data)[0]["tracks"][0]["events"],
            [[0, "on", 0, 60, 64], [96, "off", 0, 60, 0]],
        )

    def test_quantization_and_range(self):
        x = fixture(14)
        y = deepcopy(x)
        y["parts"][0]["notes"][0]["points"][1]["value"] = 8191
        self.assertRaises(CompatibilityError, export_midi, y)
        x["parts"][0]["notes"][0].update(duration="1/99999", points=[])
        self.assertRaises(CompatibilityError, export_midi, x)
