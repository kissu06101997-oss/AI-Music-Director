"""Offline admission. A path, a file extension or a project cannot confer trust."""

import hashlib
import platform
import time
import wave
from pathlib import Path

from .contracts import make
from .score import ensure, fingerprint
from .store import child


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def verify(path, expected):
    ensure(
        path.is_file()
        and not path.is_symlink()
        and path.stat().st_nlink == 1
        and 0 < path.stat().st_size <= 128 * 1024**2,
        "missing or unsafe asset",
    )
    ensure(sha(path) == expected, "unverified asset hash")
    if path.suffix.lower() == ".wav":
        with wave.open(str(path)) as f:
            ensure(
                f.getnchannels() == 2
                and f.getsampwidth() in (2, 3)
                and f.getframerate() == 44100
                and 0 < f.getnframes() <= 44100 * 30,
                "unsupported sample",
            )
            ensure(
                len(f.readframes(f.getnframes()))
                == 2 * f.getsampwidth() * f.getnframes(),
                "truncated sample",
            )
    if path.suffix.lower() == ".sf2":
        with path.open("rb") as data:
            header = data.read(12)
            ensure(
                header[:4] == b"RIFF"
                and header[8:] == b"sfbk"
                and int.from_bytes(header[4:8], "little") + 8 == path.stat().st_size,
                "bank header",
            )
    return path


def relink(root, name, expected):
    ensure(not Path(root).is_symlink() and not Path(root).is_junction(), "unsafe root")
    return verify(child(root, name), expected)


def discover(
    p, root, files, rights, platforms, features, required, smoke, quarantine, rate=48000
):
    p.need("CONTROL_PLUGINS")
    reasons: dict = {}
    system = platform.system() + "/" + platform.machine()
    if system not in platforms or rate not in (44100, 48000):
        reasons["Incompatible"] = "OS, architecture or rate"
    if not required <= features:
        reasons["Unsupported"] = sorted(required - features)
    key = fingerprint([files, system, platform.version(), rate, sorted(features)])
    if (
        not files
        or not files.keys() <= rights.keys()
        or any(
            rights[f].get("render") != "allowed"
            or rights[f].get("expires", 0) <= time.time()
            for f in files
        )
    ):
        reasons["Restricted"] = "review per-file rights"
    for name, h in files.items():
        if h in quarantine:
            reasons["Quarantined"] = h
        try:
            if not child(root, name).exists():
                reasons["Missing"] = name
            else:
                relink(root, name, h)
        except (OSError, ValueError, wave.Error, EOFError):
            reasons["Unverified"] = name
    if key not in smoke:
        reasons.setdefault("Unverified", "no matching smoke print")
    status = next(
        (
            k
            for k in (
                "Quarantined",
                "Restricted",
                "Missing",
                "Incompatible",
                "Unsupported",
                "Unverified",
            )
            if k in reasons
        ),
        "Available",
    )
    return {"key": key, "status": status, "reasons": reasons}


def bind_audio(s, part, patch, backend, rights, alternative=None, project=None):
    from .contracts import check

    check("patchMap", patch)
    if alternative:
        from .contracts import decode
        from .music_service import load

        if project is None:
            raise PermissionError("human review required")
        project.need("CONTROL_PLUGINS")
        base = project.head
        ensure(s == load(project, base), "stale binding base")
        scope = fingerprint(
            [fingerprint(s), part["id"], patch, alternative, backend, rights]
        )
        row = project.db.execute(
            "SELECT body FROM approvals WHERE rev=? AND scope=?", (base, scope)
        ).fetchone()
        if not row or decode("approval", row[0])["decision"] != "approved":
            raise PermissionError("alternative needs fresh human approval")
        patch = check("patchMap", alternative)
    ensure(
        part in s["parts"] and part["instrument"] == patch["id"].split(".")[0],
        "patch mismatch",
    )
    for note in part["notes"]:
        if note["written"] is None:
            continue
        ensure(patch["low"] <= note["sounding"] <= patch["high"], "unsupported range")
        ensure(note["technique"] in patch["actions"], "missing " + note["technique"])
        ensure(
            not note["gesture"] or note["gesture"] in patch["actions"],
            "unsupported gesture",
        )
        for point in note["points"]:
            ensure(point["control"] in patch["cc"], "unsupported control")
    return make(
        "instrumentBinding",
        id=part["id"],
        instrument=part["instrument"],
        family=patch["id"],
        profile=part["profile"],
        part=part["id"],
        score=fingerprint(s),
        backend=backend,
        patch=fingerprint(patch),
        rig="none",
        rights={k: fingerprint(v) for k, v in rights.items()},
        grant="CONTROL_PLUGINS",
        fallback="approved" if alternative else "block",
    )
