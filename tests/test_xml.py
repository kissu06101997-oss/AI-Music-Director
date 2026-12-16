import unittest

from studio.notation import CompatibilityError, export_xml, import_xml
from tests.test_music import simple


class Notation(unittest.TestCase):
    def test_basic(self):
        x = simple()
        data, _ = export_xml(x)
        self.assertEqual(import_xml(data)[0], x)
        self.assertEqual(data, export_xml(x)[0])

    def test_errors(self):
        data = export_xml(simple())[0]
        for bad in [
            b"<xml>",
            b"<!DOCTYPE x>" + data,
            data.replace(b"<duration>1", b"<duration>0"),
            data.replace(b"<pitch>", b"<staff>2</staff><pitch>"),
            data.replace(b"</note>", b"<notations><ornaments/></notations></note>"),
        ]:
            with self.assertRaises(CompatibilityError) as failure:
                import_xml(bad)
            self.assertTrue(failure.exception.report["errors"])
