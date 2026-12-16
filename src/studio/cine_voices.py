"""Closed roster of offline candidate instruments and their performance limits."""

import json
from pathlib import Path

from .cine_data import PACK

# Fundamental, tension ratios, decay seconds, contact type and exciter groups.
HEADS = {
    "Dappu": (142, [1, 1.57, 2.12, 2.67], 0.24, "heavy light", "body cut stop"),
    "Parai": (174, [1, 1.63, 2.28, 2.93], 0.19, "long short", "open rim mute"),
    "Chenda": (
        193,
        [1, 1.72, 2.37, 3.14],
        0.29,
        "leftStick rightStick",
        "center edge stop",
    ),
    "Thavil": (
        202,
        [1, 1.97, 2.88, 3.75],
        0.24,
        "fingerCap stick",
        "finger bass muted",
    ),
    "Dhol": (94, [1, 1.55, 2.04, 2.6], 0.35, "bassStick trebleStick", "bass edge stop"),
    "Dholak": (120, [1, 1.98, 2.88, 3.25], 0.22, "palm fingers", "bass open slap"),
    "Mridangam": (156, [1, 2, 3, 4.04], 0.35, "left right", "bass ring stop"),
    "Kanjira": (184, [1, 1.66, 2.31, 3.11], 0.13, "freeHand", "snap pressure closed"),
    "Ghatam": (314, [1, 1.39, 1.84, 2.79], 0.09, "left right", "mouth neck tap"),
    "Urumi": (129, [1, 1.58, 2.23, 2.8], 0.34, "rubber striker", "rub beat damp"),
    "Tabla": (
        262,
        [1, 2, 3.01, 4],
        0.24,
        "dayan bayan",
        "Dha Dhin Tin Ta Na Tun Te Ge Ke",
    ),
    "Frame": (168, [1, 1.6, 2.15, 2.7], 0.17, "left right", "center rim mute"),
    "Tom": (119, [1, 1.41, 1.91, 2.45], 0.22, "left right", "center rim mute"),
    "Taiko": (82, [1, 1.62, 2.26, 2.75], 0.42, "left right", "center edge mute"),
}
SYNTH = {
    "Kick": ("pulse", 36, 36, "sweep"),
    "Sub": ("anchor", 28, 46, "sine"),
    "SynthBass": ("anchor", 29, 48, "saw"),
    "Lead": ("hook", 60, 80, "fm"),
    "Pad": ("bed", 48, 72, "ensemble"),
    "Pluck": ("motor", 55, 80, "pluck"),
    "Arp": ("motor", 60, 81, "square"),
    "Shaker": ("pulse", 72, 72, "noise"),
    "Pulse": ("motor", 48, 65, "gate"),
    "LowPulse": ("anchor", 30, 46, "gate"),
    "Drone": ("anchor", 43, 57, "drone"),
    "Vowel": ("bed", 50, 75, "formant"),
    "FMKeys": ("bed", 48, 72, "tine"),
    "Organ": ("bed", 43, 67, "drawbar"),
    "BassGuitar": ("anchor", 28, 46, "pluck"),
    "Tanpura": ("anchor", 43, 57, "bridge"),
    "Veena": ("hook", 48, 76, "pluck meend gamaka"),
    "Atmos": ("bed", 45, 62, "haze"),
    "Grit": ("motor", 36, 59, "drive"),
    "Rise": ("lift", 60, 60, "riser"),
    "Drop": ("lift", 36, 36, "drop"),
    "Swell": ("lift", 60, 60, "swell"),
    "Whoosh": ("lift", 60, 60, "whoosh"),
    "Impact": ("lift", 36, 36, "impact"),
    "CymbalFX": ("lift", 72, 72, "metal"),
}
ORCHESTRA = {
    "Trumpet": ("brass", "hook", 58, 74),
    "Trombone": ("brass", "response", 43, 62),
    "Horn": ("brass", "hook", 46, 65),
    "Tuba": ("brass", "anchor", 30, 48),
    "Violin": ("strings", "hook", 56, 81),
    "Viola": ("strings", "bed", 50, 72),
    "Cello": ("strings", "bed", 40, 62),
    "Bass": ("strings", "anchor", 28, 46),
    "Harp": ("strings", "bed", 43, 78),
    "Upright": ("keys", "anchor", 37, 66),
    "Flute": ("winds", "hook", 60, 84),
    "Oboe": ("winds", "hook", 60, 78),
    "Bassoon": ("winds", "counter", 36, 60),
    "Clarinet": ("winds", "hook", 55, 76),
    "Timpani": ("percussion", "pulse", 34, 52),
    "Bells": ("percussion", "color", 60, 77),
}


def registry():
    result = {}

    def define(name, family, role, lo, hi, tech, tools, backend, limits, zones=None):
        result[name] = {
            "id": name,
            "family": family,
            "role": role,
            "range": [lo, hi],
            "techniques": tech,
            "effectors": tools,
            "backend": backend,
            "recoveryMs": 38 if role in ("cycle", "pulse") else 18,
            "polyphony": 1,
            "maxSeconds": 5,
            "tuning": "A440" if hi != lo else "fixed resonance",
            "rights": "VSCO-CC0-" + PACK if zones else "original",
            "zones": zones or [],
            "controls": ["velocity", "cc11", "timing"]
            + (["bend"] if name == "Veena" else []),
            "limit": limits,
            "fidelity": "candidate, no practitioner or matched reference qualification",
        }

    for name, (_, _, _, hands, hits) in HEADS.items():
        define(
            name,
            "percussion" if name in ("Frame", "Tom", "Taiko") else "regional",
            "cycle",
            60,
            60,
            hits.split(),
            hands.split(),
            "modal",
            "hypothesized modes and effectors, no recorded or authenticated local technique",
        )
    for name, (role, lo, hi, actions) in SYNTH.items():
        family = (
            "fx"
            if role == "lift" or name == "Atmos"
            else "Indian"
            if name in ("Tanpura", "Veena")
            else "electronic"
        )
        define(
            name,
            family,
            role,
            lo,
            hi,
            actions.split(),
            ["trigger"],
            "synthesis",
            "synthetic vowel only, no human choir"
            if name == "Vowel"
            else "designed mono voice, no acoustic equivalence",
        )
    zones = json.loads(Path(__file__).with_name("cinema_bank.json").read_text())
    for name in sorted({z["name"] for z in zones}):
        pool = [z for z in zones if z["name"] == name]
        family, role, lo, hi = ORCHESTRA.get(
            name,
            ("percussion", "lift" if name in ("Crash", "Gong") else "pulse", 60, 60),
        )
        define(
            name,
            family,
            role,
            lo,
            hi,
            sorted({z["art"] for z in pool}),
            ["player"],
            "sample",
            "finite sampled gestures, no true legato or independent release set",
            pool,
        )
    return result
