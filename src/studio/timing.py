from fractions import Fraction as F


def sample(frame: int, fps: F, rate: int = 48000) -> int:
    if fps <= 0 or rate <= 0 or frame < 0:
        raise ValueError("invalid clock")
    return round(frame * rate / F(fps))


def bounds(start: int, end: int, fps: F, rate: int = 48000):
    if start >= end:
        raise ValueError("cue order")
    return sample(start, fps, rate), sample(end, fps, rate)


def ticks(beat: F, ppq: int = 960):
    if beat < 0 or ppq <= 0:
        raise ValueError("invalid beat")
    return round(beat * ppq)


def musical(beat: F, changes, rate: int = 48000):
    points = [(F(c["beat"]), F(c["bpm"])) for c in changes]
    if not points or points[0][0] != 0 or beat < 0 or rate <= 0:
        raise ValueError("tempo origin")
    total = F(0)
    for i, (start, bpm) in enumerate(points):
        if bpm <= 0 or (i and start <= points[i - 1][0]):
            raise ValueError("tempo order")
        stop = min(beat, points[i + 1][0]) if i + 1 < len(points) else beat
        total += max(F(0), stop - start) * 60 / bpm
    return round(rate * total)


def timecode(frame: int, fps: F):
    n = round(fps)
    if frame < 0 or n < 1 or n > 99:
        raise ValueError("invalid timecode")
    s, f = divmod(frame, n)
    return f"{s // 3600:02}:{s // 60 % 60:02}:{s % 60:02}:{f:02}"


def frames(tc: str, fps: F):
    h, m, s, f = map(int, tc.split(":"))
    frame = ((h * 60 + m) * 60 + s) * round(fps) + f
    if timecode(frame, fps) != tc:
        raise ValueError("invalid timecode")
    return frame
