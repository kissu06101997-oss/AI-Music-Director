"""Independent R09 lab. Uses the pinned SDK checkout for headers only."""

import os
import platform
import shutil
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

from studio.build_audio import compile_native
from studio.contracts import encode
from studio.inventory import sha
from studio.store import Project, owner
from studio.workers import quarantine, review, run_worker

SDK = "4f547e8e102b47de4a8b8aaf343c73b700786372"


def probe():
    sdk = Path(".local/sdk").resolve()
    repo = sdk / "pluginterfaces"

    def git(*args):
        return subprocess.check_output(["git", "-C", repo, *args], text=True).strip()

    assert git("rev-parse", "HEAD") == SDK and not git(
        "status", "--porcelain", "--ignored"
    )
    with TemporaryDirectory() as tmp:
        root = Path(tmp)
        if os.name == "nt":
            opts = ["/I" + str(sdk)]
            flags = ["/LD", "/DFIXTURE"]
            plugin = root / "fixture.dll"
            host = root / "host.exe"
        else:
            opts = ["-I" + str(sdk)]
            flags = ["-shared", "-fPIC", "-DFIXTURE"]
            plugin = root / "fixture.so"
            host = root / "host"
        module = compile_native(root, "host", opts + flags, True)
        if platform.system() == "Darwin":
            opts += ["-framework", "AudioToolbox"]
        elif platform.system() == "Linux":
            opts += ["-ldl"]
        worker = compile_native(root, "host", opts)
        for fmt in ["VST3"] + {"Linux": ["LV2"], "Darwin": ["AU"]}.get(
            platform.system(), []
        ):
            for rate in [44100, 48000]:
                name = fmt + str(rate)
                with Project(root, name, owner(name), True) as p:
                    head = p.head
                    evidence = {}
                    for mode in ["scan", "print", "crash", "hang", "restore"]:
                        stage = p.path / mode
                        stage.mkdir()
                        shutil.copyfile(plugin, stage / plugin.name)
                        assert sha(stage / plugin.name) == module["binary"]
                        try:
                            elapsed = run_worker(
                                p,
                                host,
                                worker["binary"],
                                [mode, fmt, str(rate)],
                                stage,
                                name,
                                timeout=2 if mode == "hang" else 10,
                            )
                            assert mode in ("scan", "print", "restore")
                            evidence[mode] = elapsed
                        except RuntimeError as exc:
                            assert (
                                mode in ("crash", "hang")
                                and not (stage / "processed").exists()
                            )
                            assert (
                                ("77" in str(exc))
                                if mode == "crash"
                                else ("deadline" in str(exc))
                            )
                            with Project(root, name, owner(name)) as reopened:
                                assert worker["binary"] in quarantine(reopened)
                                try:
                                    run_worker(
                                        reopened,
                                        host,
                                        worker["binary"],
                                        ["scan", fmt, str(rate)],
                                        stage,
                                        name,
                                    )
                                except ValueError:
                                    pass
                                else:
                                    raise AssertionError("quarantine bypass")
                                # Fixture-only authorized retest. No external plugin is admitted.
                                review(reopened, worker["binary"])
                            evidence[mode] = str(exc)
                    assert p.head == head and not quarantine(p)
                    pcm = sha(p.path / "print" / "processed")
                    assert pcm == sha(p.path / "restore" / "processed")
                    print(
                        "HOST_RESULT "
                        + encode(
                            {
                                "format": fmt,
                                "rate": rate,
                                "os": platform.platform(),
                                "arch": platform.machine(),
                                "driver": "offline",
                                "block": 256,
                                "class": {
                                    "VST3": "181D014920F54649AB4404233A7512BC",
                                    "LV2": "urn:studio:test:gain",
                                    "AU": "aufx/lpas/appl",
                                }[fmt],
                                "host": worker["binary"],
                                "fixture": module["binary"]
                                if fmt != "AU"
                                else "Apple system component",
                                "sdk": SDK,
                                "compiler": worker["compiler"],
                                "pcm": pcm,
                                "results": evidence,
                                "controllerExits": 0,
                                "scope": "effect fixture, explicit parameter replay",
                            }
                        ),
                        flush=True,
                    )


if __name__ == "__main__":
    probe()
