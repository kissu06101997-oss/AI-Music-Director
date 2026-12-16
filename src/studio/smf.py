"""Bounded Standard MIDI File Type 1 reader and deterministic writer."""

from fractions import Fraction as F
from io import BytesIO
from struct import error, pack, unpack

from .performance import PPQ, compile_score
from .score import CompatibilityError, report
from .timing import ticks


def require(ok, why):
    if not ok:
        raise CompatibilityError(why)


def vlq(n):
    require(0 <= n < 2**28, "delta outside SMF range")
    out = [n & 127]
    while n >= 128:
        n >>= 7
        out.insert(0, 128 | (n & 127))
    return bytes(out)


def meta(tag, data):
    return bytes([255, tag]) + vlq(len(data)) + data


def message(e):
    _, kind, ch, a, b = e
    if kind == "tempo":
        return meta(81, a.to_bytes(3, "big"))
    if kind == "meter":
        return meta(88, bytes([a, b.bit_length() - 1, 24, 8]))
    if kind == "bend":
        v = a + 8192
        return bytes([224 + ch, v & 127, v >> 7])
    return bytes([{"on": 144, "off": 128, "cc": 176}[kind] + ch, a, b])


def compatibility():
    return report(
        preserved=[
            "part track index and name",
            "sounding MIDI number",
            "velocity",
            "tempo and meter changes",
            "CC including sustain",
            "pitch bend",
        ],
        normalised=[
            "absolute endpoints to PPQ",
            "tempo to microseconds",
            "ties merged",
            "bend to 14-bit with two-semitone RPN",
        ],
        intentionallyLossy=[
            "stable IDs, voice, rests, spelling, clef, ties, key and transposition",
            "section, locks, pickup, phrase, chord and cue labels",
            "tuning reference, technique and symbolic dynamics beyond explicit curves",
            "tradition, instrument, tonic, swara, tala, bol and gesture labels",
            "trailing unplayed silence",
        ],
    )


def projection(s, plan):
    conductor = []
    for c in s["tempo"]:
        micro = round(60000000 / F(c["bpm"]))
        require(0 < micro < 2**24, "tempo outside SMF range")
        conductor.append([ticks(F(c["beat"])), "tempo", 0, micro, 0])
    for m in s["meters"]:
        conductor.append(
            [ticks(F(m["beat"])), "meter", 0, m["numerator"], m["denominator"]]
        )
    conductor.sort(key=lambda e: e[0])
    return {
        "ppq": PPQ,
        "tracks": [{"name": s["title"], "events": conductor}, *plan["tracks"]],
    }


def export_midi(s):
    plan = compile_score(s)
    projected = projection(s, plan)
    tracks = projected["tracks"]
    out = bytearray(pack(">4sIHHH", b"MThd", 6, 1, len(tracks), PPQ))
    for track in tracks:
        body = bytearray(b"\x00" + meta(3, track["name"].encode()))
        prev = 0
        for e in track["events"]:
            body += vlq(e[0] - prev) + message(e)
            prev = e[0]
        body += b"\x00\xff\x2f\x00"
        out += b"MTrk" + pack(">I", len(body)) + body
    return bytes(out), compatibility()


def take(f, n):
    data = f.read(n)
    require(len(data) == n, "truncated SMF")
    return data


def var(f):
    v = 0
    for _ in range(4):
        c = take(f, 1)[0]
        v = v * 128 + (c & 127)
        if c < 128:
            return v
    raise CompatibilityError("invalid VLQ")


def track(f, r):
    data = BytesIO(take(f, unpack(">I", take(f, 4))[0]))
    name = None
    events = []
    t = running = 0
    while True:
        delta = var(data)
        t += delta
        status = take(data, 1)[0]
        if status == 255:
            running = 0
            tag = take(data, 1)[0]
            raw = take(data, var(data))
            if tag == 47:
                require(not raw and not data.read(1), "bad end of track")
                if delta:
                    r["normalised"].append("end padding")
                break
            if tag == 3:
                require(name is None, "multiple track names")
                name = raw.decode("utf8")
                if t:
                    r["normalised"].append("track name time")
            elif tag == 81:
                require(len(raw) == 3 and any(raw), "bad tempo")
                events.append([t, "tempo", 0, int.from_bytes(raw, "big"), 0])
            elif tag == 88:
                require(len(raw) == 4 and raw[0] > 0 and raw[1] <= 6, "bad meter")
                if raw[2:] != bytes([24, 8]):
                    r["unsupported"].append("metronome click subdivision")
                events.append([t, "meter", 0, raw[0], 2 ** raw[1]])
            else:
                r["unsupported"].append(f"meta {tag} at {t}")
            continue
        if status < 128:
            require(running, "missing running status")
            data.seek(-1, 1)
            status = running
        require(status < 240, "system or SysEx event")
        running = status
        kind, ch = divmod(status, 16)
        a = take(data, 1)[0]
        b = 0 if kind in [12, 13] else take(data, 1)[0]
        require(a < 128 and b < 128, "invalid data byte")
        if kind == 14:
            events.append([t, "bend", ch, a + 128 * b - 8192, 0])
        elif kind in [8, 9, 11]:
            label = {8: "off", 9: "on" if b else "off", 11: "cc"}[kind]
            events.append([t, label, ch, a, b])
        else:
            r["unsupported"].append(f"status {status} at {t}")
    return {"name": name or "", "events": events}


def import_midi(raw):
    require(len(raw) <= 8000000, "SMF size")
    data = BytesIO(raw)
    r = compatibility()
    try:
        magic, length, fmt, count, ppq = unpack(">4sIHHH", take(data, 14))
        require(
            magic == b"MThd"
            and length == 6
            and fmt == 1
            and count > 0
            and 0 < ppq < 32768,
            "unsupported SMF header",
        )
        tracks = []
        for _ in range(count):
            require(take(data, 4) == b"MTrk", "missing track")
            tracks.append(track(data, r))
        require(not data.read(1), "trailing bytes")
        return {"ppq": ppq, "tracks": tracks}, r
    except (UnicodeError, error) as exc:
        raise CompatibilityError("bad MIDI encoding") from exc
