"""Optional local XSD check. Supply reviewed W3C v4.0 schema files in .local/xsd."""
import hashlib
import json
from pathlib import Path

from lxml import etree

root = Path(__file__).resolve().parents[2]
local = root / ".local"
source = local / "xsd" / "musicxml.xsd"
parser = etree.XMLParser(resolve_entities=False, no_network=True)
schema = etree.XMLSchema(etree.fromstring(
    source.read_bytes().replace(b"http://www.musicxml.org/xsd/", b""),
    parser=parser, base_url=source.as_uri()))
cases = json.loads((root / "docs/validation/R03.json").read_text(encoding="utf8"))["cases"]
verified = []
for i, case in enumerate(cases, 1):
    data = (local / f"{i}.xml").read_bytes()
    if hashlib.sha256(data).hexdigest() != case["xml"]:
        raise ValueError(f"Unexpected fixture {i}")
    schema.assertValid(etree.fromstring(data, parser))
    verified.append(case["name"])
print(json.dumps({"lxml": etree.LXML_VERSION, "files": verified,
    "schemas": {file.name: hashlib.sha256(file.read_bytes()).hexdigest()
                for file in sorted(source.parent.glob("*.xsd"))}}, indent=2))
