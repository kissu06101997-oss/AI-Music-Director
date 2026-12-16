import hashlib
import json
from pathlib import Path

from jsonschema import Draft202012Validator

schema = json.loads(Path(__file__).with_name("contracts.json").read_text())
validators = {
    name: Draft202012Validator(dict(schema, **{"$ref": "#/$defs/" + name}))
    for name in schema["$defs"]
}


def encode(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), allow_nan=False)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def check(kind, obj):
    encode(obj)
    if kind not in validators or not validators[kind].is_valid(obj):
        raise ValueError("invalid " + kind)
    if kind == "cue" and obj["end"] <= obj["start"]:
        raise ValueError("empty cue")
    if kind == "performance" and obj["lastBar"] < obj["firstBar"]:
        raise ValueError("bar order")
    return obj


def make(kind, **values):
    return check(kind, dict(values, schema=kind + "/1.0"))


def decode(kind, text):
    obj = json.loads(text)
    # Explicit envelope migration for pre-release fixtures, never infer a version.
    if isinstance(obj, dict) and obj.get("schema") == kind + "/0.9":
        obj["schema"] = kind + "/1.0"
    return check(kind, obj)
