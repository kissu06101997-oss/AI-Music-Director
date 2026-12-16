"""Trusted local operator CLI. Never invoke on behalf of remote users."""

import argparse
import logging
import os
import platform
import sqlite3
import sys
from pathlib import Path

from .audio_cli import add_audio, audio_command
from .contracts import encode, make
from .demo import demo
from .jobs import Queue, scope, spec
from .music_service import add_music, music_command
from .score import CompatibilityError
from .store import Project, owner


def parser():
    p = argparse.ArgumentParser(
        prog="studio", description="Local studio owner console. Outputs JSON."
    )
    p.add_argument(
        "--root",
        type=Path,
        default=Path(os.getenv("STUDIO_HOME", "sessions")),
        help="trusted project directory",
    )
    groups = p.add_subparsers(dest="group", required=True)
    add_music(groups)
    add_audio(groups)
    from .direction_cli import add_direction

    add_direction(groups)
    cine = groups.add_parser("cinema").add_subparsers(dest="verb", required=True)
    for verb in ("compose", "revise", "render", "inspect"):
        op = cine.add_parser(verb)
        op.add_argument("project")
        op.add_argument("--base", required=True)
        if verb != "inspect":
            op.add_argument("--request-id", required=True)
        if verb == "compose":
            op.add_argument("request", help="cinema/1.0 JSON (local private draft)")
            op.add_argument("--choice", type=int, choices=[0, 1], required=True)
        if verb == "revise":
            op.add_argument("seat")
            for flag in ["first", "last", "delta"]:
                op.add_argument(flag, type=int)
            op.add_argument("reason")
    groups.add_parser("doctor", help="runtime diagnostics")
    groups.add_parser(
        "demo", help="create and verify a new fixture project"
    ).add_argument("project")
    for g, verbs in {
        "project": "create open inspect validate list update archive",
        "asset": "register list",
        "job": "list status submit run cancel approve",
        "events": "list",
        "revision": "list inspect restore undo",
    }.items():
        commands = groups.add_parser(g, help=g + " operations").add_subparsers(
            dest="verb", required=True
        )
        for v in verbs.split():
            c = commands.add_parser(v, help=v + " " + g)
            if (g, v) == ("project", "list"):
                continue
            c.add_argument("project")
            if v in [
                "restore",
                "undo",
                "archive",
                "approve",
                "register",
                "update",
                "submit",
            ]:
                c.add_argument(
                    "--base", required=True, help="expected current revision"
                )
            if v == "register":
                c.add_argument("file", help="file name inside project inbox")
                c.add_argument("--authorized", action="store_true", required=True)
                for k in ["commercial", "redistribution"]:
                    c.add_argument(
                        "--" + k,
                        choices=["allowed", "denied", "unknown"],
                        default="unknown",
                    )
            if v == "update":
                c.add_argument("title")
                c.add_argument("--request-id", help="reuse on identical retry")
            if g == "job" and v not in ["list", "run"]:
                c.add_argument("key")
            if v == "submit":
                c.add_argument("--depends", nargs="*", default=[])
                c.add_argument("--review", action="store_true")
            if g == "revision" and v in ["inspect", "restore"]:
                c.add_argument("revision")
            if g == "events":
                c.add_argument("--after", type=int, default=0)
                c.add_argument("--kind")
                c.add_argument("--correlation")
    return p


def dispatch(a):
    root = a.root.resolve()
    g = a.group
    if g in {"score", "performance", "tradition", "patch"}:
        return music_command(root, a)
    if g == "cinema":
        import json

        from .cinema import commission, reopen, revise

        with Project(root, a.project, owner(a.project)) as p:
            if a.verb == "inspect":
                return reopen(p, a.base)[0]
            if a.verb == "compose":
                rev = commission(
                    p, a.base, a.request_id, json.loads(a.request), a.choice
                )
            elif a.verb == "revise":
                rev = revise(
                    p, a.base, a.request_id, a.seat, a.first, a.last, a.delta, a.reason
                )
            else:
                try:
                    from .cine_mix import render
                except ImportError as e:
                    raise RuntimeError("missing optional render runtime") from e
                rev = render(p, a.base, a.request_id)
            return {"revision": rev, "artifacts": p.snapshot(rev)["artifacts"]}
    if g == "director":
        from .direction_cli import direction_command

        return direction_command(root, a)
    if g == "audio":
        return audio_command(root, a)
    if g == "doctor":
        return {
            "python": platform.python_version(),
            "os": platform.system(),
            "sqlite": sqlite3.sqlite_version,
            "rootExists": root.is_dir(),
            "offline": True,
        }
    if g == "demo":
        return demo(root, a.project)
    v = a.verb
    if g == "project" and v == "list":
        if not root.is_dir():
            return []
        return sorted(
            x.name
            for x in root.iterdir()
            if x.is_dir()
            and not x.is_symlink()
            and not x.is_junction()
            and (x / "index.sqlite").is_file()
        )
    with Project(root, a.project, owner(a.project), v == "create") as p:
        if g == "project":
            if v == "validate":
                return p.validate()
            if v == "update":
                return p.save(a.base, {}, a.title, request_id=a.request_id)
            if v == "archive":
                return p.archive(a.base)
            head = p.head
            return {"head": head, "state": p.snapshot(head)}
        if g == "asset":
            if v == "list":
                return p.snapshot()["assets"]
            return p.register(
                a.base,
                a.file,
                make(
                    "rights",
                    source="local inbox",
                    commercial=a.commercial,
                    redistribution=a.redistribution,
                    projectUse=a.authorized,
                ),
            )
        if g == "events":
            return list(p.events(a.after, a.kind, a.correlation))
        if g == "job":
            q = Queue(p)
            if v == "list":
                return q.jobs()
            if v == "status":
                return q.jobs()[a.key]
            if v == "submit":
                return q.submit(a.base, [spec(a.key, a.depends, approval=a.review)])
            if v == "cancel":
                return q.cancel(a.key)
            if v == "approve":
                return p.approve(a.base, scope(q.jobs()[a.key]["spec"]))
            return q.run()
        if v == "list":
            return p.history()
        if v == "inspect":
            return p.snapshot(a.revision)
        return p.restore(a.base, getattr(a, "revision", None))


def main(argv=None):
    a = parser().parse_args(argv)
    try:
        print(encode(dispatch(a)))
        return 0
    except CompatibilityError as exc:
        print(encode(exc.report))
        return 2
    except (
        ValueError,
        KeyError,
        TypeError,
        OSError,
        sqlite3.Error,
        RuntimeError,
    ) as exc:
        code = (
            3
            if isinstance(exc, PermissionError)
            else 4
            if isinstance(exc, (OSError, sqlite3.Error, RuntimeError))
            else 2
        )
        details = {"error": type(exc).__name__, "group": a.group, "exit": code}
        if a.group == "audio" and isinstance(exc, (ValueError, RuntimeError)):
            details["reason"] = str(exc)[:320]
        logging.getLogger("studio").error(encode(details))
        return code


if __name__ == "__main__":
    sys.exit(main())
