"""Closed audio records shared with headless transport clients."""

from typing import Any

D = dict[str, Any]


def obj(**fields) -> D:
    return {
        "type": "object",
        "properties": fields,
        "required": list(fields),
        "additionalProperties": False,
    }


def many(item, minimum=0):
    return {"type": "array", "items": item, "minItems": minimum, "maxItems": 100000}


def mapping(item):
    return {
        "type": "object",
        "propertyNames": ID,
        "additionalProperties": item,
        "maxProperties": 2048,
    }


def choice(*values):
    return {"enum": list(values)}


def integer(low=0, high=2147483647):
    return {"type": "integer", "minimum": low, "maximum": high}


ID = {"type": "string", "minLength": 1, "maxLength": 256}
H = {"type": "string", "pattern": "^[0-9a-f]{64}$", "maxLength": 64}
FRAME = {"type": "string", "pattern": "^(0|[1-9][0-9]{0,17})$"}
N = integer()
V = integer(0, 127)
RATE = choice(44100, 48000)
BOOL = {"type": "boolean"}
LAYOUT = {"const": ["L", "R"]}
VALUE = integer(-16384, 16383)
ACTION = obj(
    offset=integer(0, 255),
    ordinal=N,
    note=ID,
    voice=N,
    kind=choice("on", "off", "bend", "cc64", "cc11", "cc1"),
    value=VALUE,
    technique=ID,
    intended=FRAME,
    outcome=choice("applied", "rejected"),
)
PARAM = obj(units=ID, minimum=VALUE, maximum=VALUE, default=VALUE, granularity=ID)
DEFS = {
    "instrumentBinding": obj(
        id=ID,
        instrument=ID,
        family=ID,
        profile=ID,
        part=ID,
        score=H,
        backend=H,
        patch=H,
        rig={"anyOf": [choice("none"), H]},
        rights=mapping(H),
        grant=ID,
        fallback=choice("block", "approved", "preview"),
    ),
    "backendProbe": obj(
        id=ID,
        kind=choice("external", "library", "plugin"),
        binary=H,
        classID=ID,
        plugin=ID,
        os=ID,
        arch=ID,
        build=ID,
        driver=ID,
        rate=RATE,
        layout=LAYOUT,
        offline=BOOL,
        realtimeOnly=BOOL,
        block=integer(1, 256),
        latency=N,
        tail=N,
        coldMs=N,
        peakKB=N,
        streamBytes=N,
        cpuMs=N,
        evidence=H,
        date=ID,
    ),
    "patchMap": obj(
        id=ID,
        dependencies=mapping(H),
        preset=H,
        state=H,
        bank=integer(-1),
        program=integer(-1, 127),
        low=V,
        high=V,
        voices=integer(1, 128),
        actions=mapping(obj(trigger=ID, lead=N, exclusive=ID, release=ID, reset=ID)),
        layers=many(obj(low=integer(1, 127), high=integer(1, 127), sequence=ID), 1),
        cc=mapping(ID),
        bend=N,
        precision=N,
        scope=choice("note", "channel"),
        tuning=ID,
        parameters=mapping(PARAM),
    ),
    "rigMap": obj(
        id=ID,
        model=H,
        texture=H,
        units=ID,
        axes=ID,
        targets=many(ID, 1),
        controls=mapping(
            obj(
                target=ID,
                curve=many(obj(input=VALUE, output=VALUE), 2),
                contact=ID,
                release=ID,
            )
        ),
    ),
    "instrumentState": obj(
        instance=ID,
        binding=H,
        revision=ID,
        epoch=N,
        frame=FRAME,
        voices=mapping(obj(voice=N, down=BOOL, technique=ID, value=V)),
        controllers=mapping(V),
        bends=mapping(VALUE),
        parameters=mapping(VALUE),
        preset=H,
        counters=mapping(N),
        sequence=N,
        fidelity=many(ID),
    ),
    "performanceBatch": obj(
        score=H,
        performance=H,
        instance=ID,
        rate=RATE,
        epoch=N,
        frame=FRAME,
        job=ID,
        event=ID,
        actions=many(ACTION, 1),
    ),
    "renderReceipt": obj(
        render=ID,
        job=ID,
        revision=ID,
        backend=H,
        graph=H,
        timing=H,
        rate=RATE,
        layout=LAYOUT,
        start=FRAME,
        end=FRAME,
        tail=FRAME,
        dropouts=N,
        stems=mapping(H),
        qc=H,
        provenance=H,
        rights=H,
        reproducibility=ID,
        invalidation=many(ID),
    ),
}

for name, definition in DEFS.items():
    definition["properties"]["schema"] = {"const": name + "/1.0"}
    definition["required"].append("schema")


def validate_audio(kind, x):
    def require(test):
        if not test:
            raise ValueError("inconsistent " + kind)

    if kind == "patchMap":
        require(x["low"] <= x["high"] and x["actions"])
        last = 0
        for layer in x["layers"]:
            require(layer["low"] == last + 1 <= layer["high"])
            last = layer["high"]
        require(last == 127)
        for p in x["parameters"].values():
            require(p["minimum"] <= p["default"] <= p["maximum"])
    elif kind == "rigMap":
        for c in x["controls"].values():
            xs = [p["input"] for p in c["curve"]]
            require(c["target"] in x["targets"] and xs == sorted(set(xs)))
    elif kind == "performanceBatch":
        require(int(x["frame"]) % 256 == 0)
        prev = -1
        for i, a in enumerate(x["actions"]):
            require(
                a["offset"] >= prev
                and (not i or a["ordinal"] == x["actions"][i - 1]["ordinal"] + 1)
            )
            require(a["kind"] == "bend" or 0 <= a["value"] <= 127)
            prev = a["offset"]
    elif kind == "renderReceipt":
        require(
            int(x["start"]) < int(x["end"])
            and x["stems"]
            and (not x["dropouts"] or x["invalidation"])
        )
    elif kind == "instrumentBinding":
        require(
            {"samples", "instrument", "state", "preset", "visuals"}
            <= x["rights"].keys()
        )
    elif kind == "backendProbe":
        require(not (x["offline"] and x["realtimeOnly"]))
