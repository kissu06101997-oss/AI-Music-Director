"""Opt-in real instrument qualification, using pinned headers, wrappers and trusted sources."""

import os
import platform
import subprocess
from pathlib import Path

from studio.build_audio import compiler
from studio.inventory import sha

DPF = "4238e1c7f0351bbe488d79f0899c540543ac7583"
SDK = "4f547e8e102b47de4a8b8aaf343c73b700786372"
sources = Path(__file__).resolve().with_name("instruments")
sdk = Path(".local/sdk").resolve()
dpf = sdk / "DPF" / "distrho"
windows = os.name == "nt"


def compile_lab(root, formats):
    for name, key in [("DPF", DPF), ("pluginterfaces", SDK)]:

        def git(*args, name=name):
            return subprocess.check_output(
                ["git", "-C", sdk / name, *args], text=True
            ).strip()

        assert git("rev-parse", "HEAD") == key and not git(
            "status", "--porcelain", "--ignored"
        )
    cc, env = compiler()
    root.mkdir(exist_ok=True, parents=True)
    for fmt in [*formats, "host"]:
        if fmt == "AU":
            continue
        module = fmt != "host"
        files = (
            [sources / "keys.cpp", dpf / "DistrhoPluginMain.cpp"]
            if module
            else [sources / "probe.cpp"]
        )
        target = (
            fmt + (".dll" if module else ".exe")
            if windows
            else fmt + (".so" if module else "")
        )
        defines = ["DISTRHO_PLUGIN_TARGET_" + fmt] if module else []
        if windows:
            args = [
                "/nologo",
                "/std:c++20",
                "/O2",
                "/MT",
                "/EHsc",
                "/utf-8",
                "/DNDEBUG",
                "/Fe:" + target,
            ]
            if module:
                args += ["/LD", "shell32.lib", "ole32.lib", "user32.lib"]
        else:
            args = ["-std=c++20", "-O2", "-DNDEBUG", "-o", target]
            if module:
                args += ["-fPIC", "-shared"]
            if platform.system() == "Darwin":
                args += [
                    "-framework",
                    "AudioToolbox",
                    "-framework",
                    "CoreFoundation",
                    "-framework",
                    "CoreAudio",
                ]
            else:
                args += ["-ldl"]
        prefix = "/" if windows else "-"
        args.extend(prefix + "D" + x for x in defines)
        args.extend(prefix + "I" + str(x) for x in [sources, dpf, sdk])
        proc = subprocess.run(
            [cc, *args, *files],
            cwd=root,
            env=env,
            capture_output=True,
            timeout=120,
            check=False,
        )
        if proc.returncode:
            raise RuntimeError(
                (proc.stderr + proc.stdout).decode(errors="replace")[-2200:]
            )
        print(fmt, sha(root / target), flush=True)


def chord_levels(data, rate):
    """Measure both fundamentals after the second attack and before pitch bend."""
    import cmath
    import math

    window = data[rate * 15 // 100 : rate * 23 // 100]
    weights = [math.sin(math.pi * i / len(window)) ** 2 for i in range(len(window))]
    return {
        note: 2
        * abs(
            sum(
                x * weights[i] * cmath.exp(-2j * math.pi * freq * i / rate)
                for i, x in enumerate(window)
            )
        )
        / sum(weights)
        for note, freq in (("A4", 440), ("E5", 440 * 2 ** (7 / 12)))
    }


def probe():
    import array
    import math
    import shutil
    from tempfile import TemporaryDirectory

    from studio.contracts import encode
    from studio.store import Project, owner
    from studio.workers import quarantine, review, run_worker

    formats = ["VST3", "CLAP"] + {"Linux": ["LV2"], "Darwin": ["AU"]}.get(
        platform.system(), []
    )
    with TemporaryDirectory() as tmp:
        root = Path(tmp)
        compile_lab(root, formats)
        exe = root / ("host.exe" if windows else "host")
        host = sha(exe)
        for fmt in formats:
            suffix = ".dll" if windows else ".so"
            module = root / (fmt + suffix)
            plugin = sha(module) if fmt != "AU" else "Apple system DLS"
            for rate in (44100, 48000):
                for size in (128, 256):
                    name = fmt + str(rate) + str(size)
                    with Project(root, name, owner(name), True) as p:
                        head = p.head
                        evidence = {
                            "format": fmt,
                            "rate": rate,
                            "block": size,
                            "plugin": plugin,
                            "host": host,
                            "os": platform.platform(),
                            "machine": platform.machine(),
                            "DPF": DPF,
                        }
                        hashes = {}
                        for mode in [
                            "scan",
                            "print",
                            "mono",
                            "full",
                            "straight",
                            "static",
                            "crash",
                            "hang",
                            "restore",
                        ]:
                            stage = p.path / mode
                            stage.mkdir()
                            if fmt != "AU":
                                copy = stage / ("instrument" + suffix)
                                shutil.copyfile(module, copy)
                                assert sha(copy) == plugin
                            if mode == "restore":
                                shutil.copyfile(
                                    p.path / "print/preset", stage / "preset"
                                )
                                evidence["preset"] = sha(stage / "preset")
                            args = [mode, fmt, str(rate), str(size)]
                            try:
                                run_worker(
                                    p,
                                    exe,
                                    host,
                                    args,
                                    stage,
                                    name,
                                    timeout=1.5 if mode == "hang" else 15,
                                )
                            except RuntimeError as error:
                                if mode not in ("crash", "hang"):
                                    print(
                                        name,
                                        mode,
                                        (stage / "diagnostic").read_text(
                                            errors="replace"
                                        )[-320:],
                                    )
                                    raise
                                assert (
                                    ("77" in str(error))
                                    if mode == "crash"
                                    else ("deadline" in str(error))
                                )
                                assert not (stage / "processed").exists()
                                with Project(root, name, owner(name)) as reopened:
                                    assert host in quarantine(reopened)
                                    try:
                                        run_worker(
                                            reopened, exe, host, args, stage, name
                                        )
                                    except ValueError:
                                        pass
                                    else:
                                        raise AssertionError("quarantine bypass")
                                    review(reopened, host)
                                evidence[mode] = str(error)
                                continue
                            assert mode not in ("crash", "hang")
                            if mode == "scan":
                                evidence["identity"] = (
                                    (stage / "diagnostic")
                                    .read_text(errors="replace")
                                    .strip()
                                    .splitlines()[-1]
                                )
                                continue
                            audio = stage / "processed"
                            data = array.array("f", audio.read_bytes())
                            assert len(data) == (
                                8 if fmt == "AU" else 2
                            ) * rate and all(
                                math.isfinite(x) and abs(x) < 1 for x in data
                            )
                            hashes[mode] = sha(audio)
                            if mode in ("print", "mono"):
                                evidence[mode + "Chord"] = chord_levels(data, rate)
                            if mode == "print":
                                evidence["peak"] = max(map(abs, data))
                                evidence["tailPeak"] = max(
                                    map(abs, data[rate * 3 // 4 : rate])
                                )
                                evidence["endPeak"] = max(
                                    map(
                                        abs,
                                        data[
                                            -rate * 2 if fmt == "AU" else -rate // 10 :
                                        ],
                                    )
                                )
                                assert evidence["peak"] > 0.0001
                        assert head == p.head and p.validate()["head"] == head
                        evidence.update(
                            pcm=hashes,
                            controllerExits=0,
                            exactRestore=hashes["print"] == hashes["restore"],
                            distinctControls=len(set(hashes.values())) == 5,
                        )
                        print("KEYS_RESULT " + encode(evidence), flush=True)
                        assert evidence["exactRestore"] and evidence["distinctControls"]
                        assert evidence["tailPeak"] > 0
                        assert evidence["endPeak"] <= (1e-4 if fmt == "AU" else 0)
                        chord = evidence["printChord"]
                        assert min(chord.values()) > 1e-5
                        assert chord["E5"] > 2 * evidence["monoChord"]["E5"]


if __name__ == "__main__":
    probe()
