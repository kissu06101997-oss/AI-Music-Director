"""Trusted operator surface. The build directory belongs to the operator."""

import platform
from pathlib import Path

from . import audio_service as service
from .build_audio import compile_native
from .duplex import build_device, capture, devices
from .ensemble import courtyard
from .music_service import save_music
from .store import Project, owner
from .workers import quarantine, review


def add_audio(groups):
    sub = groups.add_parser(
        "audio", help="local studio prints and lab diagnostics"
    ).add_subparsers(dest="verb", required=True)
    for verb in (
        "build",
        "doctor",
        "build-device",
        "devices",
        "capture",
        "inventory",
        "bind",
        "render",
        "jobs",
        "cancel",
        "recover",
        "retest",
        "export",
        "qc",
        "provenance",
        "reference",
    ):
        c = sub.add_parser(verb)
        if verb in ("build", "doctor", "build-device", "devices"):
            continue
        c.add_argument("project")
        if verb in ("bind", "render", "reference", "export"):
            c.add_argument("--base", required=True)
        if verb in ("bind", "render", "inventory"):
            c.add_argument("--rate", type=int, choices=[44100, 48000], default=48000)
        if verb in ("bind", "render"):
            c.add_argument(
                "--bright",
                action="append",
                default=[],
                help="part ID, native Synth or Veena",
            )
        if verb in ("cancel", "retest"):
            c.add_argument("key")
        if verb == "capture":
            c.add_argument("--arm", action="store_true", required=True)
            c.add_argument("mode", choices=["loopback", "monitor"])
            c.add_argument("output")
            c.add_argument("source")


def audio_command(root, a):
    verb = a.verb
    build = service.BUILD
    if verb == "doctor":
        return {
            "system": platform.platform(),
            "instruments": list(service.PROFILES),
            "build": (build / "engine.json").is_file(),
            "device": (build / "device.json").is_file(),
            "untrustedPlugins": False,
        }
    if verb == "build":
        return compile_native(build)
    if verb == "build-device":
        return build_device(Path(".local/sdk"), build)
    if verb == "devices":
        return devices(build)
    with Project(root, a.project, owner(a.project)) as p:
        if verb == "reference":
            if "music" in p.snapshot(a.base)["artifacts"]:
                raise ValueError("create a fresh project")
            return save_music(p, a.base, courtyard())
        if verb == "inventory":
            return service.inventory(p, rate=a.rate)
        if verb == "bind":
            return {
                k: v["binding"]
                for k, v in service.plans(p, a.base, a.rate, a.bright)[1].items()
            }
        if verb == "render":
            return service.render(p, a.base, a.rate, a.bright)
        if verb == "export":
            return str(service.export(p, a.base))
        if verb == "cancel":
            return service.cancel(p, a.key)
        if verb == "recover":
            return service.recover(p)
        if verb == "retest":
            return review(p, a.key)
        if verb == "jobs":
            return {"jobs": service.jobs(p), "quarantine": quarantine(p)}
        if verb == "capture":
            return capture(p, build, a.mode, a.output, a.source)
        manifest = service.receipt(p)
        if verb == "qc":
            return service.read_json(p, manifest["receipt"]["qc"])
        return manifest
