"""Read-only applied-contact replay for headless clients. No fabricated poses."""

from .audio_service import read_json
from .cine_data import check_sources, clearance
from .cine_voices import registry
from .director import integer
from .inventory import sha
from .score import ensure, fingerprint
from .store import child


def stream(p, rev, revoked=()):
    p.need("READ_PROJECT")
    a = p.snapshot(rev)["artifacts"]
    printout = read_json(p, a["master.cinema"])
    record = read_json(p, a["direction.cinema"])
    check_sources(read_json(p, record["refs"]["selected"])["style"]["sources"], revoked)
    ensure(printout["score"] == a["music"] == record["score"], "stale performance")
    caps = registry()
    rows = read_json(p, record["refs"]["seats"])
    clearance([caps[r["instrument"]] for r in rows], revoked)
    out = []
    for r in rows:
        sid = r["seat"]
        ensure(fingerprint(caps[r["instrument"]]) == r["binding"], "stale instrument")
        stem = printout["stems"][sid]
        ensure(sha(child(p.blobs, stem["audio"])) == stem["audio"], "stale print")
        ledger = read_json(p, stem["applied"])
        ensure(len(ledger) == stem["contacts"], "lost contact")
        for ev in ledger:
            ensure(
                ev["seat"] == sid
                and ev["binding"] == r["binding"]
                and 0
                <= ev["appliedFrame"]
                < ev["end"]
                <= ev["releaseFrame"]
                <= printout["graph"]["frames"],
                "invalid contact",
            )
            for frame, action in (
                (ev["appliedFrame"], "apply"),
                (ev["releaseFrame"], "release"),
            ):
                out.append(
                    {
                        "frame": frame,
                        "kind": action,
                        "note": ev["note"],
                        "seat": sid,
                        "source": stem["applied"],
                        "ordinal": ev["ordinal"],
                    }
                )
    out.sort(key=lambda e: (e["frame"], e["kind"] == "apply", e["seat"], e["note"]))
    return [dict(e, seq=i + 1) for i, e in enumerate(out)]


def seek(events, frame):
    integer(frame, 0, 2**53 - 1)
    held = {}
    last = 0
    for e in events:
        if e["frame"] > frame:
            break
        ensure(e["seq"] == last + 1, "sequence gap")
        last += 1
        key = e["note"]
        if e["kind"] == "apply":
            ensure(key not in held, "duplicate application")
            held[key] = e
        else:
            ensure(key in held, "orphan release")
            del held[key]
    return {"offset": last, "active": held}
