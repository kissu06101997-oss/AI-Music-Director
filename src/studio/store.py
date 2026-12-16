"""Trusted local service. Clients receive methods, never a DB handle or grant issuer."""

import hashlib
import os
import re
import shutil
import sqlite3
import time
import uuid
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path

from .contracts import check, decode, digest, encode, make

CAPS = frozenset(
    [
        "READ_PROJECT",
        "WRITE_SCORE",
        "WRITE_AUDIO",
        "IMPORT_ASSETS",
        "EXPORT_FILES",
        "CONTROL_PLUGINS",
        "RUN_EXTERNAL_DAW",
        "NETWORK_RESEARCH",
        "DELETE_ASSETS",
        "APPROVE_REVISION",
    ]
)


@dataclass(frozen=True)
class Grant:
    actor: str
    project: str
    caps: frozenset[str]
    expires: float
    human: bool = False
    revision: str | None = None
    artifacts: frozenset[str] | None = None

    def require(self, p, cap):
        if (
            not self.actor
            or p != self.project
            or not time.time() < self.expires
            or cap not in CAPS & self.caps
        ):
            raise PermissionError("grant denied")


def owner(project):
    return Grant("local", project, CAPS, time.time() + 3600, True)


def child(root, name):
    if (
        not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,119}", name)
        or name.endswith(".")
        or name.split(".")[0].upper()
        in {
            "CON",
            "NUL",
            "PRN",
            "AUX",
            *[f"{s}{i}" for s in ["COM", "LPT"] for i in range(10)],
        }
    ):
        raise ValueError("unsafe name")
    path = Path(root).resolve() / name
    if (
        path.is_symlink()
        or path.is_junction()
        or path.resolve().parent != Path(root).resolve()
    ):
        raise PermissionError("link denied")
    return path


DDL = [
    "CREATE TABLE revisions(id TEXT PRIMARY KEY,meta TEXT,state TEXT)",
    "CREATE TABLE events(seq INTEGER PRIMARY KEY,id TEXT UNIQUE,body TEXT)",
    "CREATE TABLE jobs(id TEXT PRIMARY KEY,body TEXT)",
    "CREATE TABLE approvals(rev TEXT,scope TEXT,body TEXT,PRIMARY KEY(rev,scope))",
    "CREATE TABLE requests(actor TEXT,key TEXT,hash TEXT,result TEXT,PRIMARY KEY(actor,key))",
]


def uid():
    return uuid.uuid4().hex


class Project:
    def __init__(self, root, name, grant: Grant, create=False):
        self.name = name
        self.grant = grant
        self.need("READ_PROJECT")
        self.path = child(root, name)
        self.blobs = child(self.path, "blobs")
        final = child(self.path, "index.sqlite")
        db = final
        if create:
            self.need("WRITE_SCORE")
            if final.exists():
                raise FileExistsError("project exists")
            self.path.mkdir(parents=True, exist_ok=True)
            self.blobs.mkdir(exist_ok=True)
            child(self.path, "inbox").mkdir(exist_ok=True)
            db = child(self.path, uid() + ".partial")
            db.touch(exist_ok=False)
        for ext in ["-journal", "-wal", "-shm"]:
            child(self.path, db.name + ext)
        self.db = sqlite3.connect(
            db.as_uri() + "?mode=rw", uri=True, isolation_level=None
        )
        self.db.execute("PRAGMA trusted_schema=OFF")
        try:
            if create:
                with self.tx():
                    for sql in DDL:
                        self.db.execute(sql)
                    self._save(
                        make(
                            "project",
                            id=name,
                            title=name,
                            settings=make("settings", rate=48000, ppq=960),
                            assets={},
                            artifacts={},
                        ),
                        "initial",
                        "project.created",
                    )
                # Atomically expose a complete index without replacing a concurrent creator.
                self.close()
                os.link(db, final)
                db.unlink()
                self.db = sqlite3.connect(
                    final.as_uri() + "?mode=rw", uri=True, isolation_level=None
                )
                self.db.execute("PRAGMA trusted_schema=OFF")
                if self.db.execute("PRAGMA journal_mode=WAL").fetchone()[0] != "wal":
                    raise RuntimeError("local WAL unavailable")
            self.db.execute("PRAGMA synchronous=FULL")
            if self.snapshot()["id"] != name:
                raise ValueError("wrong project")
        except BaseException:
            self.close()
            raise

    def need(self, cap):
        self.grant.require(self.name, cap)
        if cap != "READ_PROJECT" and (
            self.grant.revision is not None or self.grant.artifacts is not None
        ):
            raise PermissionError("only scoped edits supported")

    def close(self):
        self.db.close()

    def __enter__(self):
        return self

    def __exit__(self, *args):
        self.close()

    @contextmanager
    def tx(self):
        self.need("READ_PROJECT")
        if self.path.is_symlink() or self.path.is_junction():
            raise PermissionError("project moved")
        child(self.path, "blobs")
        self.db.execute("BEGIN IMMEDIATE")
        try:
            yield
            self.need("READ_PROJECT")
            self.db.commit()
        except BaseException:
            self.db.rollback()
            raise

    def one(self, sql, *args):
        self.need("READ_PROJECT")
        row = self.db.execute(sql, args).fetchone()
        if not row:
            raise ValueError("missing record")
        return row[0]

    @property
    def head(self):
        return self.one("SELECT id FROM revisions ORDER BY rowid DESC LIMIT 1")

    def snapshot(self, rev=None):
        return decode(
            "project",
            self.one("SELECT state FROM revisions WHERE id=?", rev or self.head),
        )

    def history(self):
        self.need("READ_PROJECT")
        return [
            decode("revision", r)
            for (r,) in self.db.execute("SELECT meta FROM revisions ORDER BY rowid")
        ]

    def compare(self, a, b):
        x, y = [self.snapshot(i)["artifacts"] for i in (a, b)]
        return sorted(k for k in x.keys() | y.keys() if x.get(k) != y.get(k))

    def _emit(self, kind, correlation, payload, cause=None, event_id=None):
        eid = event_id or uid()
        old = self.db.execute("SELECT body FROM events WHERE id=?", (eid,)).fetchone()
        seq = self.one("SELECT COALESCE(MAX(seq),0)+1 FROM events")
        e = make(
            "event",
            id=eid,
            project=self.name,
            revision=self.head,
            seq=str(seq),
            type=kind,
            correlation=correlation,
            cause=cause or correlation,
            actor=self.grant.actor,
            payload=payload,
        )
        if old:
            prev = decode("event", old[0])
            if dict(prev, seq=e["seq"]) != e:
                raise ValueError("event conflict")
            return prev
        self.db.execute("INSERT INTO events VALUES(?,?,?)", (seq, eid, encode(e)))
        return e

    def events(self, after=0, kind=None, correlation=None):
        self.need("READ_PROJECT")
        for seq, eid, body in self.db.execute(
            "SELECT seq,id,body FROM events WHERE seq>? ORDER BY seq", (after,)
        ):
            self.need("READ_PROJECT")
            e = decode("event", body)
            if e["seq"] != str(seq) or e["id"] != eid:
                raise ValueError("event identity mismatch")
            if (not kind or e["type"] == kind) and (
                not correlation or e["correlation"] == correlation
            ):
                yield e

    def subscribe(self, callback, stop, after=0):
        while not stop.is_set():
            for e in list(self.events(after)):
                callback(e)
                after = int(e["seq"])
                if stop.is_set():
                    return
            stop.wait(0.01)

    def _save(self, state, scope, event, other=None):
        check("project", state)
        rev = uid()
        parents = [] if event == "project.created" else [self.head]
        if other and other not in parents:
            parents.append(other)
        raw = encode(state)
        meta = make(
            "revision",
            id=rev,
            parents=parents,
            root=digest(raw.encode()),
            scope=scope,
            actor=self.grant.actor,
        )
        self.db.execute("INSERT INTO revisions VALUES(?,?,?)", (rev, encode(meta), raw))
        self._verify(state)

        self._emit(event, rev, {"scope": scope})
        return rev

    def _base(self, base):
        if base != self.head:
            raise ValueError("stale revision")
        return self.snapshot(base)

    def _blob(self, stream):
        tmp = child(self.blobs, uid() + ".partial")
        with tmp.open("xb") as out:
            shutil.copyfileobj(stream, out)
            out.flush()
            os.fsync(out.fileno())
        with tmp.open("rb") as f:
            key = hashlib.file_digest(f, "sha256").hexdigest()
        dest = child(self.blobs, key)
        if dest.exists():
            tmp.unlink()
        else:
            os.replace(tmp, dest)
        return key

    def save(self, base, changes, title=None, *, request_id=None):
        from io import BytesIO

        self.grant.require(self.name, "WRITE_SCORE")
        if self.grant.revision is not None and base != self.grant.revision:
            raise PermissionError("revision denied")
        if self.grant.artifacts is not None and (
            title is not None
            or not changes
            or not self.grant.artifacts.issuperset(changes)
        ):
            raise PermissionError("artifact denied")
        actor = self.grant.actor
        fingerprint = digest(encode([base, changes, title]).encode())
        with self.tx():
            if request_id is not None:
                if not isinstance(request_id, str) or not request_id:
                    raise ValueError("invalid request")
                row = self.db.execute(
                    "SELECT hash,result FROM requests WHERE actor=? AND key=?",
                    (actor, request_id),
                ).fetchone()
                if row:
                    if row[0] != fingerprint:
                        raise ValueError("request conflict")
                    return row[1]
            state = self._base(base)
            if title is not None:
                state["title"] = title
            for key, value in changes.items():
                child(self.path, key)
                if key == "music" or key.startswith(("direction.", "master.")):
                    raise PermissionError("reserved musical score")
                kind = value["schema"].split("/")[0]
                if kind not in {
                    "score",
                    "part",
                    "performance",
                    "cueSheet",
                    "tempoMap",
                    "timeline",
                }:
                    raise ValueError("invalid artifact")
                check(kind, value)
                state["artifacts"][key] = self._blob(BytesIO(encode(value).encode()))
            revision = self._save(
                state, ",".join(sorted(changes)) or "metadata", "revision.saved"
            )
            if request_id is not None:
                self.db.execute(
                    "INSERT INTO requests VALUES(?,?,?,?)",
                    (actor, request_id, fingerprint, revision),
                )
            return revision

    def restore(self, base, target=None):
        if self.grant.artifacts is not None or self.grant.revision is not None:
            raise PermissionError("full project grant required")
        self.need("WRITE_SCORE")
        self.need("IMPORT_ASSETS")
        self.need("WRITE_AUDIO")
        with self.tx():
            self._base(base)
            if not target:
                parents = self.history()[-1]["parents"]
                if not parents:
                    raise ValueError("no parent")
                target = parents[0]
            return self._save(
                self.snapshot(target), "restore", "revision.restored", target
            )

    def register(self, base, name, rights):
        self.need("IMPORT_ASSETS")
        if not check("rights", rights)["projectUse"]:
            raise PermissionError("asset not approved")
        source = child(child(self.path, "inbox"), name)
        if not source.is_file():
            raise ValueError("missing input")
        with self.tx():
            state = self._base(base)
            with source.open("rb") as stream:
                if os.fstat(stream.fileno()).st_nlink != 1:
                    raise PermissionError("linked input")
                key = self._blob(stream)
            assets = state["assets"]
            if key in assets:
                if assets[key]["rights"] != rights:
                    raise ValueError("rights conflict")
                return key
            prov = make(
                "provenance",
                digest=key,
                actor=self.grant.actor,
                parents=[],
                operation="import",
            )
            assets[key] = make(
                "asset",
                id=key,
                name=name,
                size=child(self.blobs, key).stat().st_size,
                rights=rights,
                provenance=prov,
            )
            self._save(state, key, "asset.registered")
            return key

    def approve(self, base, scope, decision="approved"):
        self.need("APPROVE_REVISION")
        if not self.grant.human:
            raise PermissionError("human required")
        with self.tx():
            self._base(base)
            a = make(
                "approval",
                actor=self.grant.actor,
                revision=base,
                scope=scope,
                decision=decision,
            )
            self.db.execute(
                "INSERT INTO approvals VALUES(?,?,?)", (base, scope, encode(a))
            )
            self._emit(
                "approval.recorded", base, {"scope": scope, "decision": decision}
            )

    def _verify(self, state):
        for k in [*state["artifacts"].values(), *state["assets"]]:
            file = child(self.blobs, k)
            with file.open("rb") as stream:
                if hashlib.file_digest(stream, "sha256").hexdigest() != k:
                    raise ValueError("blob mismatch")
            if k in state["assets"]:
                asset = state["assets"][k]
                if (
                    asset["size"] != file.stat().st_size
                    or asset["id"] != k
                    or asset["provenance"]["digest"] != k
                ):
                    raise ValueError("asset mismatch")

    def validate(self):
        with self.tx():
            if self.one("PRAGMA integrity_check") != "ok":
                raise ValueError("database corruption")
            seen: set[str] = set()
            for m in self.history():
                state = self.snapshot(m["id"])
                if (
                    not set(m["parents"]) <= seen
                    or digest(encode(state).encode()) != m["root"]
                ):
                    raise ValueError("history mismatch")
                self._verify(state)
                seen.add(m["id"])
            count = 0
            for count, e in enumerate(self.events(), 1):
                if (
                    int(e["seq"]) != count
                    or e["revision"] not in seen
                    or e["project"] != self.name
                ):
                    raise ValueError("bad event")
            if count != self.one("SELECT COALESCE(MAX(seq),0) FROM events"):
                raise ValueError("log mismatch")
            for rev, scope, body in self.db.execute("SELECT * FROM approvals"):
                a = decode("approval", body)
                if rev not in seen or (rev, scope) != (a["revision"], a["scope"]):
                    raise ValueError("invalid approval")
            import json

            for key, body in self.db.execute("SELECT * FROM jobs"):
                job = json.loads(body)
                if check("job", job["spec"])["id"] != key or job["base"] not in seen:
                    raise ValueError("invalid job")
                if job["state"] == "done":
                    check("jobOutput", job["output"])
            return {"revisions": len(seen), "events": count, "head": self.head}

    def archive(self, base):
        import zipfile

        self.need("EXPORT_FILES")
        self.validate()
        with self.tx():
            self._base(base)
            blobs = set()
            for m in self.history():
                s = self.snapshot(m["id"])
                # The generic zip walks only top-level artifacts. A cinema project
                # contains private source evidence and nested, versioned stems.
                if "direction.cinema" in s["artifacts"]:
                    raise PermissionError(
                        "cinema archive requires nested rights review"
                    )
                if any(
                    a["rights"]["redistribution"] != "allowed"
                    for a in s["assets"].values()
                ):
                    raise PermissionError("restricted archive")
                blobs.update(s["artifacts"].values())
                blobs.update(s["assets"])
            tmp = child(self.path, uid() + ".partial")
            # A WAL database cannot be archived by copying its main file.
            from contextlib import closing
            from tempfile import TemporaryDirectory

            with TemporaryDirectory(dir=self.path) as stage:
                index = Path(stage) / "snapshot"
                source = child(self.path, "index.sqlite").as_uri() + "?mode=ro"
                with (
                    closing(sqlite3.connect(source, uri=True)) as reader,
                    closing(sqlite3.connect(index)) as dest,
                ):
                    reader.backup(dest)
                with zipfile.ZipFile(tmp, "x") as z:
                    z.write(index, "index.sqlite")
                    for k in sorted(blobs):
                        z.write(child(self.blobs, k), "blobs/" + k)
            out = child(self.path, uid() + ".zip")
            os.replace(tmp, out)
            return out.name
