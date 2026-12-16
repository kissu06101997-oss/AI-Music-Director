import hashlib
import json
from pathlib import Path

from jsonschema import Draft202012Validator

from .audio_contracts import DEFS, validate_audio

schema = json.loads(Path(__file__).with_name("contracts.json").read_text())
schema["$defs"].update(DEFS)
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
    validate_audio(kind, obj)
    if kind == "cue" and obj["end"] <= obj["start"]:
        raise ValueError("empty cue")
    if kind == "performance" and obj["lastBar"] < obj["firstBar"]:
        raise ValueError("bar order")
    if kind == "cueSheet":
        for cue in obj["cues"]:
            check("cue", cue)
    if kind == "score":
        check("tempoMap", obj["tempo"])
        ids = [part["id"] for part in obj["parts"]]
        if len(ids) != len(set(ids)):
            raise ValueError("duplicate part")
    if kind == "tempoMap":
        from fractions import Fraction

        beats = [Fraction(c["beat"]) for c in obj["changes"]]
        if not beats or beats[0] != 0 or sorted(set(beats)) != beats:
            raise ValueError("tempo order")
    return obj


def make(kind, **values):
    return check(kind, dict(values, schema=kind + "/1.0"))


def decode(kind, text):
    obj = json.loads(text)
    # Explicit envelope migration for pre-release fixtures, never infer a version.
    if isinstance(obj, dict) and obj.get("schema") == kind + "/0.9":
        obj["schema"] = kind + "/1.0"
    return check(kind, obj)
