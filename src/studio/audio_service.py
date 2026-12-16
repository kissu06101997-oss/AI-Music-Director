"""Local audio transactions. Files stay private until a complete receipt commits."""

import json
import os
import platform
import shutil
import time
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory

from .build_audio import binary
from .contracts import encode, make
from .inventory import discover, relink, sha
from .music_service import load
from .render import (
    PROFILES,
    acknowledgements,
    broadcast,
    compile_part,
    execute,
    print_part,
    profile,
    sum_plan,
)
from .score import ensure, fingerprint
from .store import child, uid
from .workers import PIANO, piano_files, quarantine

BUILD = Path(".local/audio")
LAB = Path(".local/lab5")


def table(p):
    p.db.execute(
        "CREATE TABLE IF NOT EXISTS audio_jobs(id TEXT PRIMARY KEY,base TEXT,status TEXT,completed INTEGER,expires REAL)"
    )


def jobs(p):
    p.need("READ_PROJECT")
    table(p)
    return [
        {"id": k, "base": b, "status": s, "completed": n}
        for k, b, s, n in p.db.execute(
            "SELECT id,base,status,completed FROM audio_jobs ORDER BY rowid"
        )
    ]


def cancel(p, key):
    p.need("WRITE_AUDIO")
    table(p)
    with p.tx():
        ensure(
            p.db.execute(
                "UPDATE audio_jobs SET status='cancelling' WHERE id=? AND status='running'",
                (key,),
            ).rowcount,
            "inactive job",
        )
    return key


def recover(p):
    p.need("WRITE_AUDIO")
    table(p)
    with p.tx():
        expired = list(
            p.db.execute(
                "SELECT id FROM audio_jobs WHERE status IN ('running','cancelling') AND expires<?",
                (time.time(),),
            )
        )
        for (key,) in expired:
            p.db.execute("UPDATE audio_jobs SET status='abandoned' WHERE id=?", (key,))
            p._emit("audio.recovered", key, {"reason": "expired lease"})
    return len(expired)


def read_json(p, key):
    p.need("READ_PROJECT")
    path = child(p.blobs, key)
    ensure(sha(path) == key, "stale manifest")
    return json.loads(path.read_bytes())


def receipt(p, rev=None):
    artifacts = p.snapshot(rev)["artifacts"]
    result = read_json(p, artifacts["print"])
    ensure(artifacts["music"] == result["score"], "outdated render")
    return result


def inventory(p, build=BUILD, lab=LAB, rate=48000):
    p.need("CONTROL_PLUGINS")
    denied = quarantine(p)
    previous = p.snapshot()["artifacts"].get("print")
    known = read_json(p, previous)["inventory"] if previous else {}
    out = {}
    for instrument in PROFILES:
        patch = profile(instrument)
        try:
            exe, worker = binary(build)
            files = {exe.name: worker["binary"]}
            platforms = [platform.system() + "/" + platform.machine()]
            if instrument == "Piano":
                platforms = ["Windows/AMD64"]
                root, items = piano_files(lab)
                for f, h in items.items():
                    relink(lab if f == PIANO else root, f, h)
            else:
                for f, h in patch["dependencies"].items():
                    relink(child(lab, "chamber"), f, h)
            features = set(patch["actions"]) | {fingerprint(patch)}
            result = discover(
                p,
                build,
                files,
                {exe.name: {"render": "allowed", "expires": p.grant.expires}},
                platforms,
                features,
                set(),
                {known.get(instrument)},
                denied,
                rate,
            )
            if set(patch["dependencies"].values()) & denied.keys():
                result.update(
                    status="Quarantined", reasons={"Quarantined": "dependency"}
                )
            out[instrument] = result
        except (ValueError, OSError) as err:
            out[instrument] = {
                "status": "Missing"
                if isinstance(err, FileNotFoundError) or "missing" in str(err)
                else "Unverified",
                "reasons": {
                    "asset": str(err)
                    if isinstance(err, ValueError)
                    else type(err).__name__
                },
            }
    return out


def plans(p, base, rate, bright=(), build=BUILD, lab=LAB):
    p.need("CONTROL_PLUGINS")
    s = load(p, base)
    from .commission import check_render

    check_render(p, base, s)
    ensure(s["parts"] and len(s["parts"]) <= 32, "expected one to 32 parts")
    ensure(set(bright) <= {x["id"] for x in s["parts"]}, "unknown part")
    info = inventory(p, build, lab, rate)
    _, worker = binary(build)
    result = {}
    for part in s["parts"]:
        name = part["instrument"]
        ensure(name in info, "missing patch " + name)
        row = info[name]
        ensure(
            row["status"] == "Available"
            or (
                row["status"] == "Unverified"
                and row["reasons"] == {"Unverified": "no matching smoke print"}
            ),
            name + " " + row["status"] + " - check reviewed assets or quarantine",
        )
        if row["status"] != "Available" and not p.grant.human:
            raise PermissionError("owner smoke test required")
        patch = profile(name, part["id"] in bright)
        plan = compile_part(s, part, rate, patch, worker["binary"])
        plan["inventory"] = row["key"]
        plan["cache"] = fingerprint(
            [
                part,
                s["tempo"],
                s["meters"],
                s["bars"],
                s["pickup"],
                s["tuning"],
                s["drone"],
                s["sa"],
                rate,
                worker,
                patch,
                plan["rights"],
                plan["zones"],
                "dry-256-LR-v1",
            ]
        )
        result[part["id"]] = plan
    return s, result


def store_file(p, path):
    with path.open("rb") as src:
        return p._blob(src)


def store_json(p, value):
    return p._blob(BytesIO(encode(value).encode()))


def render(p, base, rate=48000, bright=(), build=BUILD, lab=LAB):
    for cap in ("CONTROL_PLUGINS", "WRITE_AUDIO"):
        p.need(cap)
    state = p._base(base)
    s, plan = plans(p, base, rate, bright, build, lab)
    old = (
        read_json(p, state["artifacts"]["print"])
        if "print" in state["artifacts"]
        else {}
    )
    job = uid()
    key = fingerprint(s)
    table(p)
    with p.tx():
        p._base(base)
        p.db.execute(
            "INSERT INTO audio_jobs VALUES(?,?,'running',0,?)",
            (job, base, time.time() + 180),
        )
        cause = p._emit("job.started", job, {"base": base, "parts": len(plan)})["id"]

    def interrupted():
        return p.one("SELECT status FROM audio_jobs WHERE id=?", job) != "running"

    def check():
        if interrupted():
            raise InterruptedError("cancelled")
        ensure(
            p.one("SELECT expires FROM audio_jobs WHERE id=?", job) > time.time(),
            "expired lease",
        )
        p._base(base)
        p.need("WRITE_AUDIO")
        p.need("CONTROL_PLUGINS")

    try:
        with TemporaryDirectory(dir=p.path) as temp:
            root = Path(temp)
            first = next(iter(plan.values()))
            frames = first["frames"]
            ensure(
                shutil.disk_usage(root).free
                > frames * 24 * (len(plan) + 2) + 128 * 1024**2,
                "insufficient staging disk",
            )
            files: dict = {}
            rows: dict = {}
            inputs = []
            for index, part in enumerate(s["parts"]):
                check()
                pid = part["id"]
                v = plan[pid]
                stage = root / str(index)
                prior = old.get("parts", {}).get(pid)
                with p.tx():
                    event = p._emit(
                        "instrument.bound",
                        job,
                        {"binding": fingerprint(v["binding"]), "part": pid},
                        cause,
                    )["id"]
                if prior and prior["cache"] == v["cache"]:
                    stage.mkdir()
                    retained = old["receipt"]["stems"][pid]
                    path = child(p.blobs, retained)
                    ensure(sha(path) == retained, "stale stem")
                    with (
                        path.open("rb") as src,
                        (stage / "audio.raw").open("wb") as out,
                    ):
                        src.seek(-8 * frames, 2)
                        shutil.copyfileobj(src, out)
                    ensure(
                        sha(stage / "audio.raw") == prior["qc"]["pcm"], "PCM mismatch"
                    )
                    files[pid] = retained
                    rows[pid] = dict(
                        prior, reusedFrom=old["receipt"]["job"], binding=v["binding"]
                    )
                else:
                    qc = print_part(p, build, lab, stage, s, part, v, job, interrupted)
                    batches = acknowledgements(stage, v, key, job, event)
                    audio = stage / "stem.wav"
                    broadcast(stage / "audio.raw", audio, rate, job)
                    files[pid] = store_file(p, audio)
                    rows[pid] = {
                        "cache": v["cache"],
                        "qc": qc,
                        "binding": v["binding"],
                        "partHash": fingerprint(part),
                        "batch": store_json(p, batches),
                        "actions": sum(len(b["actions"]) for b in batches),
                        "origin": job,
                    }
                inputs.append((stage / "audio.raw", 0))
                with p.tx():
                    check()
                    p.db.execute(
                        "UPDATE audio_jobs SET completed=?,expires=? WHERE id=?",
                        (index + 1, time.time() + 180, job),
                    )
                    cause = p._emit(
                        "job.progress",
                        job,
                        {
                            "part": pid,
                            "completed": index + 1,
                            "pcm": rows[pid]["qc"]["pcm"],
                        },
                        event,
                    )["id"]
            ensure("Reference" not in files, "reserved part id")
            stage = root / "sum"
            stage.mkdir()
            mix = execute(
                p, build, stage, sum_plan(rate, frames), job, interrupted, inputs
            )
            broadcast(stage / "audio.raw", stage / "mix.wav", rate, job)
            files["Reference"] = store_file(p, stage / "mix.wav")
            rights = {pid: v["rights"] for pid, v in plan.items()}
            provenance = {
                "actor": p.grant.actor,
                "grant": "CONTROL_PLUGINS + WRITE_AUDIO",
                "human": p.grant.human,
                "score": key,
                "base": base,
                "plans": store_json(p, plan),
                "rights": rights,
                "worker": mix["worker"],
                "layout": ["L", "R"],
                "block": 256,
            }
            qc_hash = store_json(p, {"parts": rows, "mix": mix})
            receipt_data = make(
                "renderReceipt",
                render=uid(),
                job=job,
                revision=base,
                backend=mix["worker"]["binary"],
                graph=fingerprint(list(plan)),
                timing=fingerprint(s["tempo"]),
                rate=rate,
                layout=["L", "R"],
                start="0",
                end=str(first["end"]),
                tail=str(frames - first["end"]),
                dropouts=0,
                stems=files,
                qc=qc_hash,
                provenance=store_json(p, provenance),
                rights=store_json(p, rights),
                reproducibility="pinned offline tuple",
                invalidation=[],
            )
            manifest = {
                "score": key,
                "receipt": receipt_data,
                "parts": rows,
                "mix": mix,
                "provenance": provenance,
                "inventory": {
                    part["instrument"]: plan[part["id"]]["inventory"]
                    for part in s["parts"]
                    if part["id"] not in bright
                },
            }
            ref = store_json(p, manifest)
            refs = {
                **{"stem." + k: v for k, v in files.items()},
                **{"ack." + k: v["batch"] for k, v in rows.items()},
                "print": ref,
                "audio.plan": provenance["plans"],
            }
            for k in ("qc", "provenance", "rights"):
                refs["audio." + k] = receipt_data[k]
        with p.tx():
            check()
            ensure(
                not (
                    {receipt_data["backend"]}
                    | {
                        dep
                        for v in plan.values()
                        for dep in v["patch"]["dependencies"].values()
                    }
                )
                & quarantine(p).keys(),
                "quarantined",
            )
            state["artifacts"] = {
                k: v
                for k, v in state["artifacts"].items()
                if not k.startswith(("stem.", "ack.", "audio."))
            }
            state["artifacts"].update(refs)
            rev = p._save(state, "audio", "revision.saved")
            p.db.execute("UPDATE audio_jobs SET status='done' WHERE id=?", (job,))
            for pid, row in rows.items():
                if row["actions"] and row["origin"] == job:
                    p._emit(
                        "performance.acknowledged",
                        job,
                        {"batch": row["batch"], "actions": row["actions"], "part": pid},
                        cause,
                    )
            done = p._emit(
                "audio.rendered", job, {"manifest": ref, "score": key}, cause
            )
            p._emit("job.done", job, {"revision": rev}, done["id"])
        return rev
    except BaseException as exc:
        with p.tx():
            status = "cancelled" if isinstance(exc, InterruptedError) else "failed"
            p.db.execute("UPDATE audio_jobs SET status=? WHERE id=?", (status, job))
            p._emit("job." + status, job, {"error": type(exc).__name__}, cause)
        raise


def export(p, base):
    p.need("EXPORT_FILES")
    result = receipt(p, base)
    root = child(p.path, "exports")
    root.mkdir(exist_ok=True)
    dest = child(root, result["receipt"]["job"])
    with TemporaryDirectory(dir=root) as tmp:
        folder = Path(tmp) / "ready"
        folder.mkdir()
        for name, h in result["receipt"]["stems"].items():
            out = child(folder, name + ".wav")
            with out.open("xb") as dst, child(p.blobs, h).open("rb") as src:
                shutil.copyfileobj(src, dst)
            ensure(sha(out) == h, "export mismatch")
        for name, obj in [
            ("manifest", result),
            ("plans", read_json(p, result["provenance"]["plans"])),
            ("score", load(p, base)),
        ]:
            (folder / (name + ".json")).write_text(encode(obj), encoding="utf-8")
        p.need("EXPORT_FILES")
        ensure(not dest.exists(), "already exported")
        os.rename(folder, dest)
    return dest
