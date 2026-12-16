"""MusicXML partwise interchange with explicit, conservative boundaries."""

import re
import xml.etree.ElementTree as ET
from fractions import Fraction as F
from math import lcm

from .score import (
    CompatibilityError,
    blank,
    ensure,
    measures,
    midi,
    note,
    part,
    ratio,
    report,
    validate,
)

ART = {
    "staccato": "staccato",
    "tenuto": "tenuto",
    "accent": "accent",
    "marcato": "strong-accent",
}
CLEF = {"G": 2, "F": 4, "C": 3}


def compatibility():
    return report(
        preserved=[
            "work and part IDs",
            "title and names",
            "pitch spelling",
            "chromatic transpose",
            "voices",
            "durations",
            "ties",
            "meter",
            "key fifths",
            "clefs",
            "tempo",
            "basic dynamics and articulations",
            "3:2 time modification",
        ],
        normalised=[
            "order",
            "divisions",
            "measure and chord labels",
            "tempo decimal",
            "regular barlines",
        ],
        intentionallyLossy=[
            "movement, section, cue and phrase IDs",
            "locks",
            "instrument and tradition profiles",
            "sa, tuning, tala and drone",
            "velocity, cents, swara, bol, gesture and control curves",
            "techniques outside four notation marks",
        ],
    )


def sub(parent, tag, text=None, **attrs):
    e = ET.SubElement(parent, tag, attrs)
    if text is not None:
        e.text = str(text)
    return e


def shift(measure, amount, div):
    if amount:
        sub(
            sub(measure, "forward" if amount > 0 else "backup"),
            "duration",
            int(abs(amount) * div),
        )


def export_xml(s):
    validate(s)
    r = compatibility()
    root = ET.Element("score-partwise", version="4.0")
    work = sub(root, "work")
    sub(work, "work-number", s["id"])
    sub(work, "work-title", s["title"])
    listing = sub(root, "part-list")
    bars = list(measures(s))
    for p in s["parts"]:
        sub(sub(listing, "score-part", id=p["id"]), "part-name", p["name"])
        node = sub(root, "part", id=p["id"])
        bybar: dict = {}
        for n in p["notes"]:
            bybar.setdefault(n["measure"], []).append(n)
        for index, (mid, a, b, meter) in enumerate(bars, 1):
            measure = sub(node, "measure", number=str(index))
            if index == 1 and F(s["pickup"]):
                measure.set("implicit", "yes")
            notes = bybar.get(mid, [])
            div = lcm(
                a.denominator,
                b.denominator,
                *[F(n[k]).denominator for n in notes for k in ("duration", "onset")],
                *[F(c["beat"]).denominator for c in s["tempo"]],
            )
            if div > 1000000:
                raise CompatibilityError("divisions limit")
            attrs = sub(measure, "attributes")
            sub(attrs, "divisions", div)
            if index == 1:
                sub(sub(attrs, "key"), "fifths", s["fifths"])
            if F(meter["beat"]) == a:
                time = sub(attrs, "time")
                sub(time, "beats", meter["numerator"])
                sub(time, "beat-type", meter["denominator"])
            if index == 1:
                clef = sub(attrs, "clef")
                sub(clef, "sign", p["clef"])
                sub(clef, "line", CLEF[p["clef"]])
                if p["transpose"]:
                    sub(sub(attrs, "transpose"), "chromatic", p["transpose"])
            if p is s["parts"][0]:
                for c in s["tempo"]:
                    t = F(c["beat"])
                    if a <= t < b:
                        value = F(c["bpm"])
                        decimal = f"{float(value):.6f}".rstrip("0").rstrip(".")
                        if not F(decimal):
                            raise CompatibilityError(
                                "tempo below MusicXML projection precision"
                            )
                        if F(decimal) != value:
                            r["warnings"].append("rounded BPM " + c["bpm"])
                        sound = sub(measure, "sound", tempo=decimal)
                        if t > a:
                            sub(sound, "offset", int((t - a) * div))
            cursor = a
            chord = ""
            for n in sorted(notes, key=lambda n: (n["voice"], F(n["onset"]), n["id"])):
                t, d = F(n["onset"]), F(n["duration"])
                same = bool(chord and chord == n["chord"])
                if not same:
                    shift(measure, t - cursor, div)
                chord = n["chord"]
                if n["dynamic"]:
                    direction = sub(measure, "direction")
                    sub(sub(sub(direction, "direction-type"), "dynamics"), n["dynamic"])
                    if same:
                        sub(direction, "offset", -int(d * div))
                    sub(direction, "voice", n["voice"])
                item = sub(measure, "note", id=n["id"])
                if same:
                    sub(item, "chord")
                if n["written"] is None:
                    sub(item, "rest")
                else:
                    pitch = sub(item, "pitch")
                    for k in ["step", "alter", "octave"]:
                        sub(pitch, k, n["written"][k])
                sub(item, "duration", int(d * div))
                ties = (
                    ["stop", "start"]
                    if n["tie"] == "continue"
                    else [n["tie"]]
                    if n["tie"]
                    else []
                )
                for tie in ties:
                    sub(item, "tie", type=tie)
                sub(item, "voice", n["voice"])
                if n["triplet"]:
                    tm = sub(item, "time-modification")
                    sub(tm, "actual-notes", 3)
                    sub(tm, "normal-notes", 2)
                tech = n["technique"]
                if ties or tech in ART:
                    marks = sub(item, "notations")
                    for tie in ties:
                        sub(marks, "tied", type=tie)
                    if tech in ART:
                        sub(sub(marks, "articulations"), ART[tech])
                if tech != "normal" and tech not in ART:
                    r["unsupported"].append(n["id"] + ":" + tech)
                cursor = t + d
            shift(measure, b - cursor, div)
            sub(sub(measure, "barline", location="right"), "bar-style", "regular")
    return ET.tostring(root, encoding="utf-8", xml_declaration=True), r


CHILDREN = {
    "score-partwise": "work part-list part",
    "work": "work-number work-title",
    "part-list": "score-part",
    "score-part": "part-name",
    "part": "measure",
    "measure": "attributes note backup forward direction sound barline",
    "attributes": "divisions key time clef transpose",
    "key": "fifths",
    "time": "beats beat-type",
    "clef": "sign line",
    "transpose": "chromatic",
    "sound": "offset",
    "direction": "direction-type voice offset sound",
    "direction-type": "dynamics metronome",
    "metronome": "beat-unit per-minute",
    "dynamics": "pp p mp mf f ff",
    "forward": "duration",
    "backup": "duration",
    "note": "chord pitch rest duration tie voice type time-modification notations",
    "pitch": "step alter octave",
    "time-modification": "actual-notes normal-notes",
    "notations": "tied articulations",
    "articulations": "staccato tenuto accent strong-accent",
    "barline": "bar-style",
}
ATTRS = {
    "score-partwise": "version",
    "score-part": "id",
    "part": "id",
    "note": "id",
    "measure": "number implicit",
    "tie": "type",
    "tied": "type",
    "sound": "tempo",
    "barline": "location",
}


def inspect_tree(root, r):
    for parent in root.iter():
        tag = parent.tag
        if (
            tag in CHILDREN
            and (parent.text or "").strip()
            or (parent.tail or "").strip()
        ):
            r["unsupported"].append("mixed text in " + tag)
        if tag in ("sound", "offset", "per-minute"):
            token = parent.get("tempo") if tag == "sound" else parent.text
            ensure(
                token and re.fullmatch(r"-?[0-9]{1,14}(?:\.[0-9]{1,12})?", token),
                "numeric XML value",
            )
        for k in parent.attrib:
            if k not in ATTRS.get(tag, "").split():
                r["unsupported"].append(tag + "@" + k)
        seen = set()
        for e in parent:
            if e.tag not in CHILDREN.get(tag, "").split():
                r["unsupported"].append(tag + "/" + e.tag)
            if (
                e.tag in seen
                and tag not in ("part", "part-list", "measure")
                and e.tag not in ("part", "tie", "tied")
            ):
                raise ValueError("duplicate " + e.tag)
            seen.add(e.tag)
        if tag == "note" and parent.find("type") is not None:
            r["normalised"].append("display type via duration")
        if tag == "measure" and len(parent.findall("attributes")) > 1:
            r["unsupported"].append("mid-measure attributes")
        if tag == "barline" and (
            parent.get("location", "right") != "right"
            or parent.findtext("bar-style") not in (None, "regular")
        ):
            r["unsupported"].append("special barline")
    if r["unsupported"]:
        r["warnings"].append("unsupported XML rejected before revision")
        error = CompatibilityError("unsupported MusicXML")
        error.report.update(r, errors=["unsupported MusicXML"])
        raise error


def read_direction(e, cursor, div, tempos, dynamics):
    t = cursor + F(e.findtext("offset", "0")) / div
    sound = e if e.tag == "sound" else e.find("sound")
    met = e.find("direction-type/metronome")
    dyn = e.find("direction-type/dynamics")
    if met is not None:
        ensure(met.findtext("beat-unit") == "quarter", "non-quarter metronome")
        bpm = F(met.findtext("per-minute"))
        ensure(tempos.setdefault(t, bpm) == bpm, "conflicting tempo")
    if sound is not None:
        at = t if sound is e else t + F(sound.findtext("offset", "0")) / div
        bpm = F(sound.attrib["tempo"])
        ensure(tempos.setdefault(at, bpm) == bpm, "conflicting tempo")
    if dyn is not None:
        ensure(len(dyn) == 1, "complex dynamics")
        key = (t, e.findtext("voice", "1"))
        ensure(key not in dynamics, "duplicate dynamic")
        dynamics[key] = dyn[0].tag
    ensure(dyn is not None or met is not None or sound is not None, "empty direction")


def read_note(e, p, mid, t, d, number):
    w = e.find("pitch")
    ensure((w is None) != (e.find("rest") is None), "pitch or rest")
    pitch = None
    if w is not None:
        pitch = {
            "step": w.findtext("step"),
            "alter": int(w.findtext("alter", "0")),
            "octave": int(w.findtext("octave")),
        }
    n = note(
        e.get("id", f"N{number}"),
        t,
        d,
        None,
        measure=mid,
        voice=e.findtext("voice", "1"),
    )
    if pitch:
        n.update(written=pitch, sounding=midi(pitch) + p["transpose"])
    tm = e.find("time-modification")
    if tm is not None:
        ensure(
            (tm.findtext("actual-notes"), tm.findtext("normal-notes")) == ("3", "2"),
            "unsupported tuplet",
        )
        n["triplet"] = True
    ties = [e1.attrib["type"] for e1 in e.findall("tie")]
    tied = [e1.attrib["type"] for e1 in e.findall("notations/tied")]
    ensure(not ties or not tied or ties == tied, "tie mismatch")
    n["tie"] = {
        (): "",
        ("start",): "start",
        ("stop",): "stop",
        ("stop", "start"): "continue",
    }[tuple(ties or tied)]
    arts = e.find("notations/articulations")
    if arts is not None:
        ensure(len(arts) == 1, "multiple articulations")
        n["technique"] = {v: k for k, v in ART.items()}[arts[0].tag]
    return n


def parse(root, r):
    ensure(
        root.tag == "score-partwise" and root.get("version") == "4.0",
        "expected score-partwise 4.0",
    )
    inspect_tree(root, r)
    s = blank()
    s.update(
        id=root.findtext("work/work-number", "Score"),
        title=root.findtext("work/work-title", "Untitled"),
    )
    names = {
        e.attrib["id"]: e.findtext("part-name")
        for e in root.findall("part-list/score-part")
    }
    ensure(
        len(names) == len(root.findall("part-list/score-part"))
        and list(names) == [p.attrib["id"] for p in root.findall("part")],
        "part mismatch",
    )
    tempos: dict = {}
    total = 0
    for ix, node in enumerate(root.findall("part")):
        p = part(node.attrib["id"])
        p["name"] = names[p["id"]]
        s["parts"].append(p)
        start = F(0)
        div = 1
        meter = (4, 4)
        meters = []
        pickup = "0/1"
        fifths = 0
        for i, m in enumerate(node.findall("measure"), 1):
            attrs = m.find("attributes")
            if attrs is not None:
                ensure(m[0] is attrs, "mid-measure attributes")
                div = int(attrs.findtext("divisions", str(div)))
                ensure(div > 0, "divisions")
                if attrs.find("time") is not None:
                    meter = (
                        int(attrs.findtext("time/beats")),
                        int(attrs.findtext("time/beat-type")),
                    )
                if attrs.find("key") is not None:
                    ensure(i == 1, "changing keys")
                    fifths = int(attrs.findtext("key/fifths"))
                if attrs.find("clef") is not None:
                    p["clef"] = attrs.findtext("clef/sign")
                    ensure(
                        i == 1 and int(attrs.findtext("clef/line")) == CLEF[p["clef"]],
                        "unsupported clef",
                    )
                if attrs.find("transpose") is not None:
                    ensure(i == 1, "transpose changes")
                    p["transpose"] = int(attrs.findtext("transpose/chromatic"))
            if i == 1 or m.find("attributes/time") is not None:
                meters.append(
                    {
                        "beat": ratio(start),
                        "numerator": meter[0],
                        "denominator": meter[1],
                    }
                )
            cursor = maximum = start
            previous = None
            dynamics: dict = {}
            for e in m:
                if e.tag in ["sound", "direction"]:
                    read_direction(e, cursor, div, tempos, dynamics)
                if e.tag not in ["forward", "backup", "note"]:
                    continue
                d = F(int(e.findtext("duration")), div)
                ensure(d > 0, "invalid duration")
                if e.tag == "note":
                    total += 1
                    same = e.find("chord") is not None
                    if same:
                        ensure(previous is not None, "orphan chord")
                    t = F(previous["onset"]) if same and previous else cursor
                    n = read_note(e, p, f"M{i}", t, d, total)
                    if same and previous:
                        ensure(
                            previous["voice"] == n["voice"]
                            and previous["duration"] == n["duration"],
                            "chord mismatch",
                        )
                        n["chord"] = previous["chord"] = previous[
                            "chord"
                        ] or "Group" + str(total)
                    else:
                        cursor += d
                    n["dynamic"] = dynamics.pop((t, n["voice"]), "")
                    p["notes"].append(n)
                    previous = n
                else:
                    previous = None
                    cursor += d if e.tag == "forward" else -d
                ensure(cursor >= start, "negative cursor")
                maximum = max(cursor, maximum)
            ensure(not dynamics, "unattached dynamics")
            length = F(4 * meter[0], meter[1])
            if m.get("implicit", "no") != "no":
                ensure(
                    i == 1 and m.get("implicit") == "yes" and maximum > start,
                    "unsupported implicit measure",
                )
                length = maximum - start
                pickup = ratio(length)
            ensure(maximum <= start + length, "measure overflow")
            start += length
        header = {
            "meters": meters,
            "bars": len(node.findall("measure")),
            "pickup": pickup,
            "fifths": fifths,
        }
        if ix:
            ensure(all(s[k] == v for k, v in header.items()), "inconsistent part maps")
        s.update(header)
    if tempos:
        s["tempo"] = [
            {"beat": ratio(t), "bpm": ratio(v)} for t, v in sorted(tempos.items())
        ]
    return validate(s)


def import_xml(data):
    r = compatibility()
    r["warnings"].append(
        "Absent identities, tuning, profiles, meter, velocity and tempo use documented defaults"
    )
    try:
        text = data.decode("utf8")
        ensure(
            len(data) <= 8000000 and "<!" not in text and "\x00" not in text,
            "unsafe XML",
        )
        ensure("<?" not in text.replace("<?xml ", "", 1), "processing instruction")
        return parse(ET.fromstring(text), r), r
    except CompatibilityError:
        raise
    except (
        ValueError,
        TypeError,
        KeyError,
        ZeroDivisionError,
        ET.ParseError,
        IndexError,
        OverflowError,
    ) as err:
        raise CompatibilityError(
            "invalid or unsupported MusicXML: " + str(err)[:100]
        ) from err
