"""Build the shipped C++ worker with the local system toolchain. Trusted owner only."""

import json
import os
import platform
import shutil
import subprocess
from pathlib import Path

from .contracts import encode
from .inventory import sha
from .score import ensure


def compiler():
    if os.name != "nt":
        return "c++", os.environ.copy()
    vswhere = Path(
        os.environ["ProgramFiles(x86)"],
        "Microsoft Visual Studio",
        "Installer",
        "vswhere.exe",
    )
    vs = subprocess.check_output(
        [
            vswhere,
            "-latest",
            "-products",
            "*",
            "-requires",
            "Microsoft.VisualStudio.Component.VC.Tools.x86.x64",
            "-property",
            "installationPath",
        ],
        text=True,
    ).strip()
    init = Path(vs, "VC", "Auxiliary", "Build", "vcvars64.bat")
    ensure(init.is_file(), "install MSVC C++ build tools")
    lines = subprocess.check_output(
        f'call "{init}" >nul && set', shell=True, text=True, errors="replace"
    )
    env = dict(
        line.split("=", 1)
        for line in lines.splitlines()
        if "=" in line and not line.startswith("=")
    )
    path = next(v for k, v in env.items() if k.lower() == "path")
    return shutil.which("cl.exe", path=path), env


def compile_native(root, name="engine", flags=(), module=False):
    root = Path(root).resolve()
    root.mkdir(parents=True, exist_ok=True)
    source = Path(__file__).with_name(name + ".cpp")
    target = root / (name + (".exe" if os.name == "nt" else ""))
    if module:
        target = root / ("fixture.dll" if os.name == "nt" else "fixture.so")
    cc, env = compiler()
    if os.name == "nt":
        args = [
            "/nologo",
            "/std:c++20",
            "/O2",
            "/EHsc",
            "/MT",
            "/utf-8",
            str(source),
            "/Fe:" + target.name,
            "psapi.lib",
            *flags,
        ]
    else:
        args = ["-std=c++20", "-O2", str(source), "-o", target.name, *flags]
    proc = subprocess.run(
        [cc, *args], cwd=root, env=env, capture_output=True, check=False, timeout=120
    )
    if proc.returncode:
        raise RuntimeError((proc.stdout + proc.stderr).decode(errors="replace")[:3000])
    manifest = {
        "source": sha(source),
        "binary": sha(target),
        "system": platform.platform(),
        "compiler": sha(Path(shutil.which(cc) or cc)),
        "options": [x for x in args if x != str(source)],
    }
    (root / (("fixture" if module else name) + ".json")).write_text(encode(manifest))
    return manifest


def binary(root, name="engine"):
    path = Path(root) / (name + (".exe" if os.name == "nt" else ""))
    record = json.loads((path.parent / (name + ".json")).read_text())
    ensure(
        record["system"] == platform.platform()
        and record["source"] == sha(Path(__file__).with_name(name + ".cpp"))
        and record["binary"] == sha(path),
        "rebuild audio worker",
    )
    return path, record


if __name__ == "__main__":
    print(encode(compile_native(".local/audio")))
