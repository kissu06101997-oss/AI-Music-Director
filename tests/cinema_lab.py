"""Opt-in full productions in fixed private roots. Resume at the last saved revision."""

import json
import sys
import time
from pathlib import Path

from studio.audio_service import read_json
from studio.cine_mix import render
from studio.cine_plan import PROFILES
from studio.cinema import commission, revise
from studio.director import document
from studio.inventory import sha
from studio.store import Project, owner

ROOT = Path("sessions/Cinema").resolve()
OUT = Path("renders/Cinema").resolve()
TEXT = [
    "Powerful Telugu mass hero entrance with two answering drummers, silence then a brass arrival.",
    "A villain approaches. Contract the low figure and let the space answer.",
    "South Indian commercial dance with a regular foot pulse and two breaks.",
    "Gentle emotional underscore passing from oboe to strings.",
    "Urgent action chase with a shifting motor and accent hits.",
    "Devotional instrumental study over a steady tonic without text.",
    "An intimate romantic exchange between winds and strings.",
    "Suspense and horror, a rising swell interrupted by silence.",
    "Epic Western orchestral handoffs across two centers.",
    "Folk festival study with electronic replies after the exposed percussion.",
    "Hindustani Bhupali inspired study, sustained tonic and Tintal.",
    "Carnatic Hamsadhwani inspired exchange with Adi cycles.",
    "Western pop song guide with a verse, pre and changed chorus.",
    "Electronic club arrangement, two builds with contrasting drops.",
    "Large mixed Indian and Western orchestra, crossing drum cycles and changing colors.",
]


def write(path, data):
    path.write_text(
        json.dumps(data, indent=2, ensure_ascii=False, allow_nan=False) + "\n",
        encoding="utf8",
    )


def receipt(p, rev):
    return read_json(p, p.snapshot(rev)["artifacts"]["master.cinema"])


def cue(i, alt=False):
    genre = list(PROFILES)[i]
    name = f"T{i + 1:02}" + ("B" if alt else "")
    path = OUT / name
    path.mkdir(parents=True, exist_ok=True)
    start = time.perf_counter()
    req = {"schema": "cinema/1.0", "text": TEXT[i], "style": genre, "seed": 710 + i}
    choice = i % 2 ^ int(alt)
    print(name, genre, "start", flush=True)
    with Project(
        ROOT, name, owner(name), not (ROOT / name / "index.sqlite").exists()
    ) as p:
        initial = p.history()[0]["id"]
        a = commission(p, initial, "create", req, choice)
        b = render(p, a, "original")
        r = receipt(p, b)
        print(name, "original", r["wall"], r["pauses"], flush=True)
        if alt:
            write(
                path / "index.json", {"name": name, "original": b, "hash": r["master"]}
            )
            return
        s = read_json(p, r["score"])
        seat = "S01" if not i else max(r["stems"], key=lambda k: r["stems"][k]["rms"])
        target = next(part for part in s["parts"] if part["id"] == seat)
        bar = (
            31
            if not i
            else int(target["notes"][len(target["notes"]) // 2]["measure"][1:])
        )
        c = revise(
            p,
            b,
            "trim",
            seat,
            bar,
            bar,
            -10,
            "Reduce crowded roll before the stop"
            if not i
            else "Test greater separation by easing the highest dry RMS player at its central phrase",
        )
        d = render(p, c, "revision")
        new = receipt(p, d)
        diff = [
            k for k, v in r["stems"].items() if new["stems"][k]["audio"] != v["audio"]
        ]
        assert (
            diff == [seat]
            and sum(int(v["reused"]) for v in new["stems"].values())
            == len(r["stems"]) - 1
        )
        for x, y in zip(s["parts"], read_json(p, new["score"])["parts"], strict=True):
            if x["id"] != seat:
                assert x == y
            else:
                assert all(
                    n == m or n["measure"] == "M" + str(bar)
                    for n, m in zip(x["notes"], y["notes"], strict=True)
                )
        if p.head == d:
            p.restore(d, b)
        assert receipt(p, p.head) == r and sha(p.blobs / r["master"]) == r["master"]
        assert r["master"] != new["master"]
        p.validate()
        write(
            path / "index.json",
            {
                "name": name,
                "genre": genre,
                "original": b,
                "revised": d,
                "restored": p.head,
                "change": document(p, d, "cinema")["changes"][0],
                "seconds": time.perf_counter() - start,
            },
        )
        print(name, "verified", time.perf_counter() - start, flush=True)


if __name__ == "__main__":
    for arg in sys.argv[1:] or map(str, range(1, 16)):
        cue(int(arg.rstrip("B")) - 1, arg.endswith("B"))
