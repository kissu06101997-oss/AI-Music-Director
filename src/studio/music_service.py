"""Local music commands. File paths stay within the selected project."""

import json
import os
from io import BytesIO

from .contracts import digest, encode
from .notation import export_xml, import_xml
from .performance import bind, compile_score
from .score import (
    PROFILES,
    CompatibilityError,
    blank,
    edit,
    ensure,
    fingerprint,
    migrate,
    note,
    part,
    validate,
)
from .smf import export_midi, import_midi, projection
from .store import Project, child, owner, uid


def load(p, base):
    artifacts = p.snapshot(base)["artifacts"]
    key = artifacts.get("music") or artifacts.get("score")
    ensure(key, "missing musical score")
    data = child(p.blobs, key).read_bytes()
    ensure(digest(data) == key, "score mismatch")
    value = json.loads(data)
    return migrate(value) if value["schema"] == "score/1.0" else validate(value)


def save_music(p, base, s, origin=None, change=None):
    p.need("WRITE_SCORE")
    validate(s)
    with p.tx():
        state = p._base(base)
        ensure(
            "direction.cinema" not in state["artifacts"], "use scoped cinema revision"
        )
        exists = "music" in state["artifacts"]
        previous = load(p, base) if exists else None
        if previous:
            if change:
                ensure(edit(previous, **change) == s, "scope mismatch")
            elif previous["locks"]:
                raise PermissionError("protected score")
        data = encode(s).encode()
        key = p._blob(BytesIO(data))
        state["artifacts"]["music"] = key
        rev = p._save(state, "music", "revision.saved")
        info = {"score": key}
        event_type = "score.created"
        if previous:
            event_type = (
                "score.part.changed"
                if previous["parts"] != s["parts"]
                else "score.saved"
            )
        event = p._emit(event_type, rev, info)

        def record(kind, details):
            p._emit(kind, rev, details, event["id"])

        if change and previous != s:
            record("score.note.changed", change)
        if origin:
            record("notation.imported", origin)
        for field, kind in [("tempo", "tempo.changed"), ("meters", "meter.changed")]:
            if (
                not previous
                or previous[field] != s[field]
                or (field == "meters" and previous["pickup"] != s["pickup"])
            ):
                record(kind, info)
        for item in s["parts"]:
            if not previous or item not in previous["parts"]:
                record(
                    "tradition.profile.applied",
                    {"part": item["id"], "profile": item["profile"]},
                )
        return rev


def revise(p, base, pid, first, last, technique, velocity=None):
    change = {"pid": pid, "first": first, "last": last, "technique": technique}
    if velocity is not None:
        change["velocity"] = velocity
    return save_music(p, base, edit(load(p, base), **change), change=change)


def record(p, base, actions):
    p.need("WRITE_SCORE")
    correlation = uid()
    with p.tx():
        p._base(base)
        cause = base
        for kind, details in actions:
            cause = p._emit(kind, correlation, details, cause)["id"]
    return correlation


def roundtrip(p, base):
    s = load(p, base)
    xml, xr = export_xml(s)
    reopened, xi = import_xml(xml)
    data, mr = export_midi(s)
    actual, mi = import_midi(data)
    plan = compile_score(s)
    ensure(actual == projection(s, plan), "MIDI discrepancy")
    ensure(export_xml(reopened)[0] == xml, "notation discrepancy")
    actions = [
        (k, {"digest": digest(b)})
        for k, b in [
            ("notation.exported", xml),
            ("notation.imported", xml),
            ("articulation.compiled", data),
            ("midi.compiled", data),
            ("midi.exported", data),
            ("midi.imported", data),
        ]
    ]
    return {
        "correlation": record(p, base, actions),
        "xml": digest(xml),
        "midi": digest(data),
        "reports": [xr, xi, mr, mi],
    }


def dry_run(p, base, pid, manifest):
    s = load(p, base)
    result = bind(s, pid, manifest)
    record(
        p,
        base,
        [
            ("articulation.compiled", {"score": result["score"]}),
            (
                "patch.binding.validated",
                {
                    "part": pid,
                    "patch": manifest["id"],
                    "missing": len(result["report"]["unsupported"]),
                },
            ),
        ],
    )
    return result


def add_music(groups):
    for name, verbs in {
        "score": "create inspect validate import-json import-musicxml inspect-midi export-musicxml export-midi roundtrip revise",
        "performance": "compile",
        "tradition": "list inspect",
        "patch": "dry-run",
    }.items():
        commands = groups.add_parser(name, help="symbolic " + name).add_subparsers(
            dest="verb", required=True
        )
        for v in verbs.split():
            c = commands.add_parser(v, help=v + " " + name)
            if name == "tradition":
                if v == "inspect":
                    c.add_argument("profile")
                continue
            c.add_argument("project")
            if v in ["create", "import-musicxml", "import-json", "revise"]:
                c.add_argument("--base", required=True)
            if v.startswith(("import-", "export-")) or v == "inspect-midi":
                c.add_argument("file", help="single filename within inbox or exports")
                if v.startswith("export-") or v == "import-musicxml":
                    c.add_argument("--accept-loss", action="store_true")
            if v in ["revise", "dry-run"]:
                c.add_argument("part")
            if v == "revise":
                c.add_argument("first", type=int)
                c.add_argument("last", type=int)
                c.add_argument("technique")
                c.add_argument("--velocity", type=int)
            if v == "dry-run":
                c.add_argument(
                    "--patch", choices=["basic", "extended"], default="basic"
                )


def require_review(a, r):
    if not a.accept_loss:
        error = CompatibilityError("review projection and pass --accept-loss")
        error.report.update(r, errors=[str(error)])
        raise error


def music_command(root, a):
    if a.group == "tradition":
        return sorted(PROFILES) if a.verb == "list" else PROFILES[a.profile]
    with Project(root, a.project, owner(a.project)) as p:
        v = a.verb
        base = getattr(a, "base", p.head)
        if v == "create":
            ensure("music" not in p.snapshot(base)["artifacts"], "score exists")
            s = blank()
            s["parts"] = [dict(part("Cello"), notes=[note("N1")])]
            return save_music(p, base, s)
        if v.startswith("import-") or v == "inspect-midi":
            p.need("IMPORT_ASSETS")
            source = child(child(p.path, "inbox"), a.file)
            ensure(
                source.is_file()
                and source.stat().st_nlink == 1
                and source.stat().st_size <= 8000000,
                "invalid input",
            )
            data = source.read_bytes()
            if v == "inspect-midi":
                parsed, r = import_midi(data)
                record(
                    p,
                    base,
                    [("midi.imported", {"digest": digest(data), "report": encode(r)})],
                )
                return {"projection": parsed, "report": r}
            if v == "import-json":
                obj = json.loads(data)
                return save_music(
                    p,
                    base,
                    migrate(obj) if obj["schema"] == "score/1.0" else obj,
                    origin={"digest": digest(data), "source": "json"},
                )
            s, r = import_xml(data)
            require_review(a, r)
            return {
                "revision": save_music(
                    p, base, s, origin={"digest": digest(data), "report": encode(r)}
                ),
                "report": r,
            }
        if v == "revise":
            return revise(p, base, a.part, a.first, a.last, a.technique, a.velocity)
        if v == "roundtrip":
            return roundtrip(p, base)
        s = load(p, base)
        if v == "inspect":
            return s
        if v == "validate":
            return {"valid": True, "score": fingerprint(s)}
        if v == "compile":
            plan = compile_score(s)
            record(
                p,
                base,
                [
                    ("articulation.compiled", {"score": fingerprint(s)}),
                    ("midi.compiled", {"plan": fingerprint(plan)}),
                ],
            )
            return plan
        if v == "dry-run":
            instrument = next(
                (i["instrument"] for i in s["parts"] if i["id"] == a.part), None
            )
            mapping = {"normal": "plain"}
            if a.patch == "extended":
                mapping.update(legato="connected", accent="emphasize")
            return dry_run(
                p,
                base,
                a.part,
                {"id": a.patch, "instrument": instrument, "actions": mapping},
            )
        p.need("EXPORT_FILES")
        data, r = export_midi(s) if v == "export-midi" else export_xml(s)
        require_review(a, r)
        folder = child(p.path, "exports")
        folder.mkdir(exist_ok=True)
        dest = child(folder, a.file)
        tmp = child(folder, uid() + ".partial")
        with tmp.open("xb") as stream:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        os.link(tmp, dest)
        tmp.unlink()
        info = {"digest": digest(data), "report": encode(r)}
        kinds = (
            ["articulation.compiled", "midi.compiled", "midi.exported"]
            if v == "export-midi"
            else ["notation.exported"]
        )
        record(p, base, [(k, info) for k in kinds])
        return {"file": a.file, "digest": digest(data), "report": r}
