"""Symbolic source of truth. Positions are absolute quarter-note fractions."""

import json
from copy import deepcopy
from fractions import Fraction as F
from pathlib import Path

from jsonschema import Draft202012Validator

from .contracts import check, digest, encode
from .timing import musical

SCHEMA = json.loads(Path(__file__).with_name("music.json").read_text())
VALIDATORS = {k: Draft202012Validator(v) for k, v in SCHEMA["$defs"].items()}
BASIC = ["normal", "staccato", "tenuto", "accent", "marcato", "legato", "tremolo"]


def ensure(condition, message):
    if not condition:
        raise ValueError(message)


def ratio(x):
    v = F(x)
    return f"{v.numerator}/{v.denominator}"


def profile(pid, tradition, sub, techniques, roles, bols):
    return {
        "schema": "tradition/1.0",
        "id": pid,
        "tradition": tradition,
        "subtradition": sub,
        "reviewOwner": "studio-fixtures-unreviewed",
        "techniques": techniques,
        "roles": roles,
        "bols": bols,
        "low": 0,
        "high": 127,
    }


SWARA = ["Sa", "Re", "Ga", "Ma", "Pa", "Dha", "Ni"]
PROFILES = {
    p["id"]: p
    for p in [
        profile("western", "Western", "orchestral", BASIC, [], []),
        profile(
            "hindustani", "Indian", "Hindustani melodic", BASIC + ["meend"], SWARA, []
        ),
        profile(
            "carnatic",
            "Indian",
            "Carnatic melodic",
            BASIC + ["gamaka"],
            ["Sa", "Ri", "Ga", "Ma", "Pa", "Dha", "Ni"],
            [],
        ),
        profile(
            "tabla",
            "Indian",
            "Hindustani tabla",
            ["normal", "stroke"],
            [],
            ["Dha", "Dhin", "Na", "Tin", "Tun", "Ta", "Te", "Ge", "Ke"],
        ),
    ]
}


def validate_profile(p):
    ensure(
        VALIDATORS["profile"].is_valid(p) and p["low"] <= p["high"], "invalid tradition"
    )


def blank():
    return {
        "schema": "scoreIR/1.0",
        "id": "Score",
        "title": "Study",
        "movement": "Movement",
        "section": "Section",
        "cues": [],
        "fifths": 0,
        "sa": 60,
        "drone": 48,
        "tuning": "440/1",
        "tala": {"name": "unspecified", "cycle": 1},
        "tempo": [{"beat": "0/1", "bpm": "120/1"}],
        "meters": [{"beat": "0/1", "numerator": 4, "denominator": 4}],
        "pickup": "0/1",
        "bars": 1,
        "locks": [],
        "parts": [],
    }


def part(pid, profile="western"):
    return {
        "id": pid,
        "name": pid,
        "instrument": pid,
        "profile": profile,
        "clef": "G",
        "transpose": 0,
        "notes": [],
    }


def written(pitch):
    steps = "CCDDEFFGGAAB"
    return {
        "step": steps[pitch % 12],
        "alter": int(pitch % 12 in (1, 3, 6, 8, 10)),
        "octave": pitch // 12 - 1,
    }


def midi(w):
    return (
        (w["octave"] + 1) * 12
        + {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}[w["step"]]
        + w["alter"]
    )


def note(nid, onset=0, duration=1, pitch=60, bar=1, **options):
    n = {
        "id": nid,
        "voice": "1",
        "measure": f"M{bar}",
        "onset": ratio(onset),
        "duration": ratio(duration),
        "written": None if pitch is None else written(pitch),
        "sounding": pitch,
        "cents": 0,
        "velocity": 80,
        "dynamic": "",
        "tie": "",
        "technique": "normal",
        "phrase": "phrase",
        "chord": "",
        "triplet": False,
        "swara": "",
        "bol": "",
        "gesture": "",
        "points": [],
    }
    return {**n, **options}


def measures(s):
    meters = s["meters"]
    j = 0
    start = F(0)
    pickup = F(s["pickup"])
    for i in range(1, s["bars"] + 1):
        if j + 1 < len(meters) and F(meters[j + 1]["beat"]) == start:
            j += 1
        m = meters[j]
        ensure(F(m["beat"]) <= start and (i != 1 or F(m["beat"]) == 0), "meter origin")
        length = F(m["numerator"] * 4, m["denominator"])
        if i == 1 and pickup:
            ensure(0 < pickup < length, "pickup")
            length = pickup
        end = start + length
        if j + 1 < len(meters):
            ensure(F(meters[j + 1]["beat"]) >= end, "meter boundary")
        yield f"M{i}", start, end, m
        start = end
    ensure(j == len(meters) - 1, "unused meter")


def address(s, beat):
    for mid, a, b, _ in measures(s):
        if a <= beat < b:
            return mid, beat - a
    raise ValueError("outside score")


def from_ticks(tick, ppq=960):
    ensure(tick >= 0 and ppq > 0, "tick")
    return F(tick, ppq)


def from_samples(sample, tempo, rate=48000):
    ensure(sample >= 0 and rate > 0, "sample")
    musical(F(0), tempo, rate)
    left = F(sample, rate)
    for i, c in enumerate(tempo):
        start, bpm = F(c["beat"]), F(c["bpm"])
        if i + 1 < len(tempo):
            span = (F(tempo[i + 1]["beat"]) - start) * 60 / bpm
            if left >= span:
                left -= span
                continue
        return start + left * bpm / 60


def validate(s, profiles=None):
    profiles = PROFILES if profiles is None else profiles

    def exact(value):
        if isinstance(value, dict):
            for item in value.values():
                exact(item)
        elif isinstance(value, list):
            for item in value:
                exact(item)
        else:
            ensure(not isinstance(value, float), "floating score value")

    exact(s)
    ensure(VALIDATORS["score"].is_valid(s), "invalid Score IR")
    encode(s)
    bars = {i: (a, b) for i, a, b, _ in measures(s)}
    end = bars[f"M{s['bars']}"][1]
    ensure(F(s["tuning"]) > 0, "tuning")
    musical(end, s["tempo"])
    ensure(F(s["tempo"][-1]["beat"]) < end, "tempo outside work")
    used = set()

    def unique(i):
        ensure(i not in used, "duplicate id")
        used.add(i)

    for label in ["id", "movement", "section"]:
        unique(s[label])
    for m in bars:
        unique(m)
    for p in s["parts"]:
        unique(p["id"])
        ensure(p["profile"] in profiles, "unknown profile")
        pr = profiles[p["profile"]]
        validate_profile(pr)
        voices: dict = {}
        ties: dict = {}
        groups: dict = {}
        counts: dict = {}
        for n in sorted(p["notes"], key=lambda n: F(n["onset"])):
            unique(n["id"])
            t, d = F(n["onset"]), F(n["duration"])
            ensure(n["measure"] in bars and d > 0 and n["voice"].strip(), "bad note")
            a, b = bars[n["measure"]]
            ensure(a <= t < t + d <= b, "measure mismatch")
            v = n["voice"]
            group = (v, t, d, n["chord"])
            if v in voices and voices[v][1] > t:
                ensure(n["chord"] and voices[v][0] == group, "voice overlap")
            voices[v] = (group, t + d)
            if n["chord"]:
                ensure(groups.setdefault(n["chord"], group) == group, "chord mismatch")
                counts[group] = counts.get(group, 0) + 1
            w = n["written"]
            ensure(n["technique"] in pr["techniques"], "unknown technique")
            ensure(not n["swara"] or n["swara"] in pr["roles"], "unknown swara")
            ensure(not n["bol"] or n["bol"] in pr["bols"], "unknown bol")
            if w is None:
                ensure(
                    n["sounding"] is None
                    and not any(
                        n[k]
                        for k in [
                            "tie",
                            "chord",
                            "points",
                            "gesture",
                            "swara",
                            "bol",
                            "cents",
                        ]
                    )
                    and n["technique"] == "normal",
                    "rest intent",
                )
                continue
            pitch = n["sounding"]
            ensure(
                pitch == midi(w) + p["transpose"] and pr["low"] <= pitch <= pr["high"],
                "sounding mismatch",
            )
            key = (v, pitch)
            if n["tie"] in ["stop", "continue"]:
                ensure(ties.pop(key, None) == t, "invalid tie")
            if n["tie"] in ["start", "continue"]:
                ensure(key not in ties, "duplicate tie")
                ties[key] = t + d
            if n["gesture"]:
                ensure(
                    n["gesture"] in pr["techniques"]
                    and any(c["control"] == "bend" for c in n["points"]),
                    "missing gesture",
                )
            last: dict = {}
            for c in n["points"]:
                k = c["control"]
                at = F(c["at"])
                ensure(at > last.get(k, -1) and (at <= d or k == "cc64"), "curve time")
                ensure(k == "bend" or 0 <= c["value"] <= 127, "controller range")
                last[k] = at
        ensure(not ties, "open tie")
        ensure(all(size > 1 for size in counts.values()), "singleton chord")
    for lock in s["locks"]:
        ensure(
            lock["part"] in {p["id"] for p in s["parts"]}
            and lock["first"] <= lock["last"] <= s["bars"],
            "invalid lock",
        )
    return s


def migrate(old):
    check("score", old)
    s = blank()
    s["tempo"] = [{"beat": c["beat"], "bpm": c["bpm"]} for c in old["tempo"]["changes"]]
    s["meters"] = [{k: v for k, v in m.items() if k != "schema"} for m in old["meters"]]
    end = max(
        [F(n["onset"]) + F(n["duration"]) for p in old["parts"] for n in p["notes"]]
        + [F(1)]
    )
    s["bars"] = 20000
    for i, (_, _, b, _) in enumerate(measures(s), 1):
        if b >= end:
            s["bars"] = i
            break
    for p in old["parts"]:
        new = part(p["id"])
        for n in p["notes"]:
            mid, _ = address(s, F(n["onset"]))
            new["notes"].append(
                note(
                    n["id"],
                    n["onset"],
                    n["duration"],
                    n["pitch"],
                    measure=mid,
                    cents=n["cents"],
                    velocity=n["velocity"],
                    technique=n["articulation"],
                )
            )
        s["parts"].append(new)
    return validate(s)


def edit(s, pid, first, last, technique, velocity=None):
    validate(s)
    ensure(1 <= first <= last <= s["bars"], "scope")
    for lock in s["locks"]:
        ensure(
            lock["part"] != pid or lock["last"] < first or lock["first"] > last,
            "locked",
        )
    out = deepcopy(s)
    targets = [
        n
        for p in out["parts"]
        if p["id"] == pid
        for n in p["notes"]
        if first <= int(n["measure"][1:]) <= last and n["written"]
    ]
    ensure(targets, "empty scope")
    for n in targets:
        n["technique"] = technique
        if velocity is not None:
            n["velocity"] = velocity
    return validate(out)


def fingerprint(s):
    return digest(encode(s).encode())


def report(**kw):
    return {
        "preserved": [],
        "normalised": [],
        "intentionallyLossy": [],
        "unsupported": [],
        "warnings": [],
        "errors": [],
        **kw,
    }


class CompatibilityError(ValueError):
    def __init__(self, reason):
        super().__init__(reason)
        self.report = report(errors=[reason], unsupported=[reason])
