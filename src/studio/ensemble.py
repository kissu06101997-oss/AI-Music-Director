"""A fixed original score fixture, Evening Courtyard. Quarter-note units."""

from fractions import Fraction as F

from .render import PROFILES
from .score import blank, note, part, ratio, validate


def point(ctrl, at, value):
    return {"control": ctrl, "at": ratio(at), "value": value}


def courtyard():
    s = blank()
    s.update(
        title="Evening Courtyard",
        bars=32,
        sa=57,
        drone=45,
        tala={"name": "Tintal", "cycle": 16},
        tempo=[{"beat": "0/1", "bpm": "96/1"}],
    )
    players = {
        i: part(i, {"Tabla": "tabla", "Veena": "carnatic"}.get(i, "western"))
        for i in PROFILES
    }
    s["parts"] = list(players.values())
    for instrument in ["Bass", "Cello"]:
        players[instrument]["clef"] = "F"

    def add(inst, bar, at, duration, pitch, velocity=74, **kw):
        track = players[inst]["notes"]
        track.append(
            note(
                inst + str(len(track)),
                (bar - 1) * 4 + F(at),
                F(duration),
                pitch,
                bar,
                velocity=velocity,
                **kw,
            )
        )

    # Non-overlapping calibration attacks, then a four-bar call and response.
    for i, vel in enumerate([48, 96]):
        add("Piano", 1, i * 2, 1, 69, vel, phrase="calibration")
    chords = [
        (33, 45, 60, 64, 69),
        (29, 53, 60, 65, 69),
        (36, 48, 60, 64, 67),
        (31, 55, 59, 62, 67),
        (38, 50, 57, 62, 65),
        (33, 52, 57, 60, 64),
        (29, 53, 57, 60, 65),
        (40, 52, 56, 59, 64),
    ]
    melody = [
        (69, 67, 64, 60),
        (65, 64, 60, 57),
        (60, 64, 67, 69),
        (67, 62, 59, 62),
        (65, 62, 60, 57),
        (60, 64, 67, 64),
        (65, 64, 60, 57),
        (59, 62, 64, 68),
    ]
    swara = {57: "Sa", 60: "Ga", 62: "Ma", 64: "Pa", 67: "Ni", 69: "Sa"}
    motif = [
        (57, 60, 64),
        (64, 62, 60),
        (60, 64, 67),
        (67, 64, 62),
        (62, 60, 57),
        (57, 64, 69),
        (69, 67, 64),
        (64, 62, 57),
    ]
    bols = [
        "Dha",
        "Dhin",
        "Dhin",
        "Dha",
        "Dha",
        "Dhin",
        "Dhin",
        "Dha",
        "Na",
        "Tin",
        "Tin",
        "Na",
        "Na",
        "Dhin",
        "Dhin",
        "Dha",
    ]
    for bar in range(2, 33):
        if bar == 16:
            continue
        i = (bar - 2) % 8
        if bar == 32:
            i = 0
        bass, cello, low, mid, high = chords[i]
        pulse = 8 if 17 <= bar <= 24 else 0
        for j, k in enumerate([low, mid, high, mid]):
            if bar == 32 and j > 0:
                break
            add(
                "Piano",
                bar,
                j,
                F(3, 4),
                k,
                [76, 58, 67, 55][j] + pulse,
                points=[point("cc64", 0, 127), point("cc64", F(3, 2), 0)]
                if j == 0
                else [],
            )
        if bar >= 3:
            add("Bass", bar, 0, 1, bass, 85 + pulse)
            if bar < 32:
                add("Bass", bar, F(5, 2), 1, bass, 68 + pulse)
        if bar >= 4:
            add(
                "Cello",
                bar,
                0,
                2,
                cello,
                100 if bar == 4 else 71 + pulse,
                points=[
                    point("cc11", 0, 92),
                    point("cc11", 1, 125),
                    point("cc11", 2, 100),
                ],
            )
            if bar < 32:
                add("Cello", bar, 2, F(7, 4), mid - 12, 69 + pulse)
        if 5 <= bar <= 31 and (bar % 4 in [0, 1] or bar >= 17):
            for j, (at, d) in enumerate(
                [(0, 1), (1, F(1, 2)), (F(3, 2), F(1, 2)), (2, F(7, 4))]
            ):
                add(
                    "Violin",
                    bar,
                    at,
                    d,
                    melody[i][j],
                    (77 if j in (0, 3) else 66) + pulse,
                    technique="tenuto" if j == 3 else "normal",
                )
        if 6 <= bar <= 31:
            add("Percussion", bar, F(3, 2), F(1, 2), low + 12, 64 + pulse)
            add("Percussion", bar, F(7, 2), F(1, 2), mid + 12, 56 + pulse)
        if 7 <= bar <= 31:
            add(
                "Synth",
                bar,
                0,
                4,
                low,
                49 + pulse,
                points=[
                    point("cc1", 0, 9),
                    point("cc1", 2, 90),
                    point("cc1", 4, 21),
                    point("cc11", 0, 70),
                    point("cc11", 3, 113),
                    point("cc11", 4, 62),
                ],
            )
        if 9 <= bar <= 31:
            for j in range(4):
                bol = bols[((bar - 9) * 4 + j) % 16]
                add(
                    "Tabla",
                    bar,
                    j,
                    F(3, 4),
                    57,
                    ([83, 60, 68, 59][j] + pulse),
                    technique="stroke",
                    bol=bol,
                )
                if bar >= 17 and j in (1, 3):
                    add(
                        "Tabla",
                        bar,
                        j + F(3, 4),
                        F(1, 4),
                        57,
                        45,
                        technique="stroke",
                        bol="Na",
                    )
        if 10 <= bar <= 31 and (bar % 4 in [2, 3] or bar >= 21):
            for j, k in enumerate(motif[i]):
                gesture = j == 2
                add(
                    "Veena",
                    bar,
                    [0, F(3, 4), 2][j],
                    [F(3, 4), F(5, 4), 2][j],
                    k,
                    70 + pulse,
                    swara=swara[k],
                    technique="gamaka" if gesture else "normal",
                    gesture="gamaka" if gesture else "",
                    points=[
                        point("bend", t, v)
                        for t, v in [
                            (0, 0),
                            (F(1, 4), 4800),
                            (F(1, 2), 400),
                            (F(3, 4), 3200),
                            (1, 0),
                        ]
                    ]
                    if gesture
                    else [],
                )
    return validate(s)
