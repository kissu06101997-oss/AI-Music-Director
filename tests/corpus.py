"""Original deterministic musical fixtures. No recordings or third-party content."""

import tempfile
from fractions import Fraction as F
from pathlib import Path

from studio.contracts import encode
from studio.music_service import dry_run, load, revise, roundtrip, save_music
from studio.notation import ART, export_xml, import_xml
from studio.score import blank, ensure, fingerprint, note, part, validate
from studio.smf import export_midi, import_midi
from studio.store import Project, owner
from tests.stress import point

NAMES = [
    "melody",
    "piano",
    "orchestra",
    "voices",
    "tempo",
    "meter",
    "pickup",
    "ties",
    "chords",
    "triplet",
    "clarinet",
    "dynamics",
    "sustain",
    "bend",
    "curve",
    "string",
    "bansuri",
    "meend",
    "tabla",
    "ensemble",
]


def fixture(i):
    s = blank()
    s.update(id=f"Work{i}", title=NAMES[i - 1], cues=["Cue1"])

    def add(name, mode="western"):
        p = part(name, mode)
        s["parts"].append(p)
        return p

    p = add(
        {
            2: "piano",
            11: "clarinet",
            16: "violin",
            17: "bansuri",
            18: "sitar",
            19: "tabla",
            20: "piano",
        }.get(i, "flute"),
        {17: "hindustani", 18: "hindustani", 19: "tabla"}.get(i, "western"),
    )
    p["notes"] = [
        note("A"),
        note("B", 1, pitch=62),
        note("C", 2, pitch=64),
        note("R", 3, pitch=None),
    ]
    if i in (2, 4, 9):
        p["notes"][0]["chord"] = "triad"
        p["notes"].extend(
            [note("E", pitch=64, chord="triad"), note("G", pitch=67, chord="triad")]
        )
        if i != 9:
            p["notes"].append(note("Bass", 0, 4, 48, voice="2"))
    if i == 3:
        for name, pitch, clef in [
            ("cello", 48, "F"),
            ("viola", 55, "C"),
            ("violin", 72, "G"),
        ]:
            add(name).update(clef=clef, notes=[note(name + "One", 0, 4, pitch)])
    if i == 5:
        s["tempo"].append({"beat": "3/2", "bpm": "100/1"})
    if i == 6:
        s["bars"] = 2
        s["meters"].append({"beat": "4/1", "numerator": 6, "denominator": 8})
        p["notes"].append(note("D", 4, 3, 65, 2))
    if i == 7:
        s.update(pickup="1/1", bars=2)
        for n in p["notes"][1:]:
            n["measure"] = "M2"
    if i == 8:
        s["bars"] = 2
        p["notes"] = [
            note("Long", 0, 4, tie="start"),
            note("Finish", 4, 2, 60, 2, tie="stop"),
        ]
    if i == 10:
        p["notes"] = [
            note(f"T{j}", F(j, 3), F(1, 3), 60 + j, triplet=True) for j in range(3)
        ]
    if i == 11:
        p["transpose"] = -2
        s["fifths"] = 2
        for n in p["notes"][:3]:
            n["sounding"] -= 2
    if i == 12:
        p["notes"] = [
            note(
                f"D{j}",
                j,
                pitch=63 + j,
                technique=k,
                dynamic=["pp", "mp", "f", "ff"][j],
            )
            for j, k in enumerate(ART)
        ]
    if i == 13:
        p["notes"][0]["points"] = [point(0, "cc64", 127), point(2, "cc64", 0)]
    if i == 14:
        p["notes"][0].update(
            cents=12, points=[point(0, "bend", -3000), point(1, "bend", 2200)]
        )
    if i == 15:
        p["notes"][0]["points"] = [
            point(F(j, 4), "cc11", 24 + j * 20) for j in range(5)
        ]
    if i == 16:
        p["notes"][0]["technique"] = "legato"
    if i == 17:
        for n, role in zip(p["notes"][:3], ["Sa", "Re", "Ga"], strict=True):
            n["swara"] = role
    if i == 18:
        p["notes"][0].update(
            swara="Sa",
            gesture="meend",
            technique="meend",
            points=[
                point(0, "bend", 0),
                point(F(1, 2), "bend", 2000),
                point(1, "bend", 6000),
            ],
        )
    if i == 19:
        s["tala"] = {"cycle": 16, "name": "tintal"}
        for n, bol in zip(p["notes"][:3], ["Dha", "Dhin", "Na"], strict=True):
            n.update(bol=bol, technique="stroke")
    if i == 20:
        s.update(
            bars=256,
            tala={"cycle": 16, "name": "tintal"},
            meters=[{"beat": "0/1", "numerator": 64, "denominator": 4}],
        )
        for name, mode in [
            ("violin", "western"),
            ("cello", "western"),
            ("tabla", "tabla"),
            ("veena", "carnatic"),
        ]:
            staff = add(name, mode)
            for j in range(1, 26):
                item = note(
                    name + str(j), (j - 1) * 64, 1, 48 if name == "cello" else 60, j
                )
                if name == "tabla":
                    item.update(bol="Dha", technique="stroke")
                if name == "veena":
                    item.update(
                        gesture="gamaka",
                        swara="Sa",
                        points=[
                            point(0, "bend", 0),
                            point(F(1, 3), "bend", -500),
                            point(1, "bend", 0),
                        ],
                    )
                staff["notes"].append(item)
        p["notes"].append(note("Tail", F(16383) + F(1, 7), F(2, 7), 72, 256))
    return validate(s)


def notation_view(s):
    out = {
        k: s[k] for k in ["id", "title", "bars", "pickup", "meters", "tempo", "fifths"]
    }
    for p in s["parts"]:
        view = {k: p[k] for k in ["name", "transpose", "clef"]}
        for n in p["notes"]:
            view[n["id"]] = {
                k: n[k]
                for k in [
                    "voice",
                    "measure",
                    "onset",
                    "duration",
                    "written",
                    "sounding",
                    "dynamic",
                    "tie",
                    "triplet",
                ]
            }
            view[n["id"]].update(
                chord=bool(n["chord"]),
                technique=n["technique"] if n["technique"] in ART else "normal",
            )
        out[p["id"]] = view
    return out


def verify_midi(s, actual):
    ppq = actual["ppq"]
    ensure(ppq == 960 and len(actual["tracks"]) == 1 + len(s["parts"]), "MIDI header")
    conductor = actual["tracks"][0]["events"]
    ensure(
        [(e[0], e[3]) for e in conductor if e[1] == "tempo"]
        == [
            (round(F(c["beat"]) * ppq), round(60000000 / F(c["bpm"])))
            for c in s["tempo"]
        ],
        "tempo map",
    )
    ensure(
        [(e[0], e[3], e[4]) for e in conductor if e[1] == "meter"]
        == [
            (round(F(c["beat"]) * ppq), c["numerator"], c["denominator"])
            for c in s["meters"]
        ],
        "meter map",
    )
    error = F(0)
    count = 0
    for p, track in zip(s["parts"], actual["tracks"][1:], strict=True):
        ensure(p["name"] == track["name"], "part association")
        active: dict = {}
        notes = []
        for t, k, ch, a, b in track["events"]:
            if k == "on":
                ensure(ch not in active, "overlap")
                active[ch] = (t, a, b)
            elif k == "off":
                on, pitch, vel = active.pop(ch)
                ensure(pitch == a, "wrong off")
                notes.append((on, pitch, vel, t - on))
        ensure(not active, "dangling")
        expected = []
        for n in p["notes"]:
            if not n["written"] or n["tie"] in ("stop", "continue"):
                continue
            d = F(n["duration"])
            if n["tie"] == "start":
                d += sum(
                    F(z["duration"])
                    for z in p["notes"]
                    if z["tie"] == "stop" and z["sounding"] == n["sounding"]
                )
            expected.append(
                (F(n["onset"]) * ppq, n["sounding"], n["velocity"], d * ppq)
            )
        for a, b in zip(sorted(notes), sorted(expected), strict=True):
            ensure(a[1:3] == b[1:3], "pitch or velocity")
            error = max(error, abs(a[0] - b[0]), abs(a[3] - b[3]))
            count += 1
    ensure(error <= 1, "drift")
    return count, str(error)


def run_corpus(xml_dir=None):
    cases = []
    for i in range(1, 21):
        s = fixture(i)
        xml = export_xml(s)[0]
        if xml_dir:
            Path(xml_dir, f"{i}.xml").write_bytes(xml)
        data = export_midi(s)[0]
        ensure(xml == export_xml(s)[0] and data == export_midi(s)[0], "repeat export")
        imported = import_xml(xml)[0]
        ensure(notation_view(s) == notation_view(imported), "notation mismatch")
        count, error = verify_midi(s, import_midi(data)[0])
        with (
            tempfile.TemporaryDirectory() as root,
            Project(root, "test", owner("test"), True) as p,
        ):
            base = save_music(p, p.head, s)
            evidence = roundtrip(p, base)
            ensure(
                len(list(p.events(correlation=evidence["correlation"]))) == 6,
                "missing event",
            )
            del evidence["correlation"]
            pid = "cello" if i == 20 else s["parts"][0]["id"]
            first, last = (17, 24) if i == 20 else (1, 1)
            rev = revise(
                p,
                base,
                pid,
                first,
                last,
                "normal" if i in [12, 18, 19] else "accent",
                velocity=96,
            )
            after = load(p, rev)
            hashes = lambda score: {
                staff["id"]: fingerprint(staff) for staff in score["parts"]
            }
            before_hash, after_hash = hashes(s), hashes(after)
            ensure(
                [k for k in before_hash if before_hash[k] != after_hash[k]] == [pid],
                "scope",
            )
            if i == 20:
                delta = [
                    a["id"]
                    for a, b in zip(
                        s["parts"][2]["notes"], after["parts"][2]["notes"], strict=True
                    )
                    if a != b
                ]
                ensure(
                    delta == ["cello" + str(j) for j in range(17, 25)], "bar isolation"
                )
                evidence["changedNotes"] = delta
                evidence["before"] = before_hash
                evidence["after"] = after_hash
                revised = roundtrip(p, rev)
                evidence["revisedXml"] = revised["xml"]
                evidence["revisedMidi"] = revised["midi"]
                ensure(revised["xml"] != evidence["xml"], "notation unchanged")
                old_tracks = import_midi(data)[0]["tracks"]
                new_tracks = import_midi(export_midi(after)[0])[0]["tracks"]
                ensure(
                    [
                        t["name"]
                        for t, u in zip(old_tracks, new_tracks, strict=True)
                        if t != u
                    ]
                    == ["cello"],
                    "unrelated MIDI change",
                )
                evidence["swaps"] = []
                for name, mapping in [
                    ("basic", {"normal": "plain"}),
                    ("extended", {"normal": "plain", "accent": "strong"}),
                ]:
                    result = dry_run(
                        p, rev, pid, {"id": name, "instrument": pid, "actions": mapping}
                    )
                    ensure(
                        result["score"] == fingerprint(after) and load(p, rev) == after,
                        "patch mutation",
                    )
                    evidence["swaps"].append(
                        [name, result["score"], result["report"]["unsupported"]]
                    )
                ensure(
                    [v[2] for v in evidence["swaps"]] == [["accent"], []],
                    "binding mismatch",
                )
            restored = p.restore(rev, base)
            ensure(encode(load(p, restored)) == encode(s), "restore")
            evidence.update(
                name=s["title"],
                notes=count,
                maxTickError=error,
                changedPart=pid,
                restored=True,
                deterministic=True,
                events=[e["type"] for e in p.events()],
            )
            cases.append(evidence)
    return {"cases": cases, "metadataExtensions": False, "repeatExports": 2}
