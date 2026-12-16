"""Print isolated original studies with repeat and controller controls."""

import json
import sys
from fractions import Fraction as F
from pathlib import Path
from tempfile import TemporaryDirectory

from studio.audio_service import BUILD, LAB
from studio.build_audio import binary
from studio.contracts import encode
from studio.ensemble import point
from studio.render import PROFILES, broadcast, compile_part, print_part, profile
from studio.score import blank, note, part, validate
from studio.store import Project, owner

ROOT = Path("renders/Qualification")
PITCH = {
    "Piano": 69,
    "Violin": 64,
    "Cello": 50,
    "Bass": 36,
    "Percussion": 72,
    "Synth": 69,
    "Tabla": 57,
    "Veena": 57,
}
BOLS = ["Dha", "Dhin", "Na", "Tin", "Tun", "Ta", "Te", "Ge", "Ke"]


def study(name, expression=True, extended=False):
    s = blank()
    s.update(bars=10, sa=57, drone=45, title=name + " gestures")
    v = part(name, {"Tabla": "tabla", "Veena": "carnatic"}.get(name, "western"))
    s["parts"] = [v]
    center = PITCH[name]
    patch = profile(name)

    def add(t, length, pitch, velocity=76, action="normal", points=None, voice="1"):
        kw = {}
        if name == "Tabla":
            kw["bol"] = action if action in BOLS else "Tin"
            action = "stroke"
        elif action == "gamaka":
            kw.update(gesture=action, swara="Sa")
        controls = points or []
        if not expression:
            controls = [p for p in controls if p["control"] != "cc11"]
        v["notes"].append(
            note(
                "N" + str(len(v["notes"])),
                t,
                length,
                pitch,
                1 + int(t // 4),
                velocity=velocity,
                voice=voice,
                technique=action,
                points=controls,
                **kw,
            )
        )

    for i, vel in enumerate((42, 76, 110)):
        add(4 * i, 3, center, vel)
    add(12, 1, patch["low"], 78)
    add(14, 1, patch["high"], 82)
    action = {
        "Cello": "accent",
        "Synth": "staccato",
        "Bass": "staccato",
        "Violin": "tenuto",
        "Tabla": "Na",
        "Veena": "gamaka",
    }.get(name, "normal")
    bends = [
        point("bend", t, value)
        for t, value in [(0, 0), (F(1, 2), 5100), (1, -1400), (2, 3200), (3, 0)]
    ]
    add(16, 3, center, 76, action, bends if name == "Veena" else [])
    expressive = [point("cc11", 0, 45), point("cc11", 1, 124), point("cc11", 3, 70)]
    if name == "Synth":
        expressive.extend([point("cc1", 0, 4), point("cc1", 3, 110)])
    if name == "Piano":
        expressive.extend([point("cc64", 0, 127), point("cc64", F(7, 2), 0)])
    if name == "Veena":
        expressive += bends
    add(20, 3, center, 84, "gamaka" if name == "Veena" else "normal", expressive)
    for j, k in enumerate([0, 4, 7]):
        add(24 + j, F(3 - j), min(patch["high"], center + k), 60, voice=str(j + 1))
    if name == "Tabla":
        pattern = (
            BOLS + ["Dha", "Dhin", "Tin", "Na", "Dha", "Dhin", "Na"]
            if extended
            else ["Dha", "Dhin", "Tin", "Na"] * 4
        )
        for i, bol in enumerate(pattern):
            add(
                28 + F(i, 2),
                F(1, 2),
                57,
                90 if i % 4 == 0 else 68,
                bol,
                [point("cc1", 0, 0), point("cc1", F(1, 3), 84)] if bol == "Ge" else [],
            )
        add(36, 2, 57, 93, "Dha")
    else:
        for i, step in enumerate([0, 2, 3, 5, 7, 5, 3, 2, 0, -2, 0, 3, 5, 3, 2, 0]):
            add(
                28 + F(i, 2),
                F(1, 2),
                min(patch["high"], center + step),
                56 + (i * 11) % 39,
            )
        add(36, 3, center, 85, action, bends if name == "Veena" else [])
    return validate(s)


def run(label):
    out = ROOT / label
    out.mkdir(parents=True, exist_ok=False)
    _, worker = binary(BUILD)
    with (
        TemporaryDirectory() as work,
        Project(work, "Studies", owner("Studies"), True) as p,
    ):
        for name in PROFILES:
            modes = (
                ["main", "repeat", "noExpression"] if label != "Before" else ["main"]
            )
            if name == "Tabla" and label != "Before":
                modes.append("allBols")
            results = {}
            for mode in modes:
                score = study(name, mode != "noExpression", mode == "allBols")
                v = score["parts"][0]
                plan = compile_part(score, v, 48000, profile(name), worker["binary"])
                stage = p.path / (name + mode)
                results[mode] = print_part(
                    p, BUILD, LAB, stage, score, v, plan, "lab", lambda: False
                )
                if mode in ("main", "allBols"):
                    key = name if mode == "main" else "TablaVocabulary"
                    broadcast(stage / "audio.raw", out / (key + ".wav"), 48000, key)
                    (out / (key + ".json")).write_text(
                        encode({"score": score, "plan": plan})
                    )
            if "repeat" in results:
                assert (
                    results["main"]["pcm"]
                    == results["repeat"]["pcm"]
                    != results["noExpression"]["pcm"]
                )
            (out / (name + ".qc.json")).write_text(json.dumps(results))
            print(name, results["main"]["peak"], flush=True)


if __name__ == "__main__":
    run(sys.argv[1])
