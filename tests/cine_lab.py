"""Opt-in offline instrument disclosure and measured trials."""

import json
import platform
import sys
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from studio.cine_data import BANK, PACK
from studio.cine_dsp import np, perform, preflight, sample
from studio.cine_voices import registry
from studio.score import fingerprint


def catalogue(caps):
    aliases = dict(
        zip(
            [
                "Concert_bass_drum",
                "Tom-toms",
                "Cymbals",
                "Frame_drums",
                "Shakers",
                "Tubular_bells",
                "French_horn",
                "Double_bass",
                "Bass_guitar",
                "Upright_piano",
                "Electric_piano",
                "FM",
                "Sub-bass",
                "Riser",
                "Downlifter",
                "Atmosphere",
            ],
            [
                "BigDrum",
                "Tom",
                "Crash",
                "Frame",
                "Shaker",
                "Bells",
                "Horn",
                "Bass",
                "BassGuitar",
                "Upright",
                "FMKeys",
                "Lead",
                "Sub",
                "Rise",
                "Drop",
                "Atmos",
            ],
            strict=True,
        )
    )
    rows = []
    for path in [
        "research/INDIAN_REGIONAL_INSTRUMENT_RESEARCH",
        "architecture/EXPANDED_INSTRUMENT_CATALOGUE",
    ]:
        section = "regional studies"
        for line in (
            Path("docs/" + path + ".md").read_text(encoding="utf8").splitlines()
        ):
            if line.startswith("## Existing station"):
                break
            if line.startswith("## "):
                section = line[3:]
            if not line.startswith("| "):
                continue
            label = line.split("|")[1].strip()
            if label in ("Instrument", "Profile", "ID and tradition"):
                continue
            key = label.split(",")[0]
            name = aliases.get(key.replace(" ", "_"), key)
            ok = name in caps
            rows.append(
                {
                    "item": label,
                    "section": section,
                    "study": name if ok else None,
                    "status": "PARTIAL" if ok else "BLOCKED",
                    "owner": "instrument lead and rights reviewer",
                    "needs": "matched references, contact and player validation"
                    if ok
                    else "cleared performances, context and releases"
                    if "Voice" in section
                    else "verified design or asset, mapping and qualification",
                }
            )
    return rows


def trial(c):
    preflight(c)
    cases = []
    for a in c["techniques"]:
        for pitch in sorted(set(c["range"])):
            results = []
            for v in (42, 78, 112):
                ev = {
                    "note": "Test",
                    "start": 0,
                    "end": 12000,
                    "gesture": a,
                    "position": 220,
                    "pitch": pitch,
                    "velocity": v,
                    "points": [],
                    "duration": "1/1",
                    "effector": c["effectors"][0],
                }
                if a in ("gamaka", "meend"):
                    ev["points"] = [
                        {"control": "bend", "at": t, "value": x}
                        for t, x in [("0/1", -3000), ("1/1", 0)]
                    ]
                x, log = perform(c, [ev], 48000, [])
                assert not x[-1024:].any() and np.array_equal(
                    x, perform(c, [ev], 48000, [])[0]
                )
                results.append(
                    [
                        round(float(np.linalg.norm(x)), 6),
                        int(np.argmax(abs(x) > 1e-5)),
                        log[0]["releaseFrame"],
                    ]
                )
            assert len({r[0] for r in results}) == 3
            cases.append({"action": a, "pitch": pitch, "levels": results})
    try:
        perform(c, [ev], 48000, [], lambda: True)
    except InterruptedError:
        pass
    else:
        raise AssertionError()
    return cases


def main():
    caps = registry()
    rows = catalogue(caps)
    data = {
        "pack": PACK,
        "platform": platform.platform(),
        "python": sys.version,
        "numpy": np.__version__,
        "voices": len(caps),
        "backends": dict(Counter(c["backend"] for c in caps.values())),
        "qualified": 0,
        "catalogueCount": len(rows),
        "catalogue": rows,
        "sourceBytes": sum(
            (BANK / z["sha"]).stat().st_size for c in caps.values() for z in c["zones"]
        ),
        "players": {},
        "bench": [],
    }
    for name, c in caps.items():
        data["players"][name] = dict(
            {k: v for k, v in c.items() if k != "zones"},
            digest=fingerprint(c),
            cases=trial(c),
            level="L1 study",
            tradition="regional hypothesis"
            if c["family"] in ("regional", "Indian")
            else "studio design"
            if c["backend"] == "synthesis"
            else "concert study",
        )
    for n in [1, 2, 4]:
        sample.cache_clear()
        for mode in ["cold decoded cache", "repeat"]:
            start = time.perf_counter()
            cpu = time.process_time()
            with ThreadPoolExecutor(n) as pool:
                out = list(
                    pool.map(
                        trial,
                        [
                            caps[k]
                            for k in (
                                "Trumpet",
                                "Oboe",
                                "Cello",
                                "Harp",
                                "Dhol",
                                "Pluck",
                                "Kick",
                                "Lead",
                            )
                        ],
                    )
                )
            data["bench"].append(
                {
                    "workers": n,
                    "mode": mode,
                    "wall": time.perf_counter() - start,
                    "cpu": time.process_time() - cpu,
                    "hash": fingerprint(out),
                }
            )
    assert len({x["hash"] for x in data["bench"]}) == 1
    print(data["catalogueCount"], data["backends"], data["sourceBytes"], flush=True)
    Path("docs/validation/PHASE_6B_INSTRUMENTS.json").write_text(
        json.dumps(data, indent=2) + "\n", encoding="utf8"
    )


if __name__ == "__main__":
    main()
