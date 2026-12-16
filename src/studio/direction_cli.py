"""Trusted local console and a separately grant-bound proposal interface."""

import json
import sys

from .commission import commission, feedback
from .director import document, fields, plan_scope, propose
from .score import ensure, fingerprint
from .store import Project, owner


def add_direction(groups):
    verbs = groups.add_parser("director").add_subparsers(dest="verb", required=True)
    for verb in ("brief", "compose", "inspect", "feedback", "review"):
        cmd = verbs.add_parser(verb)
        cmd.add_argument("project")
        if verb != "inspect":
            cmd.add_argument("--base", required=True)
        if verb in ("brief", "compose", "feedback"):
            cmd.add_argument("--request-id", required=True)
        if verb == "compose":
            cmd.add_argument("--choice", type=int, choices=[0, 1], required=True)
            cmd.add_argument("--draft", action="store_true")
            cmd.add_argument(
                "--sources",
                action="store_true",
                help="read authorized observations on stdin",
            )
        if verb == "review":
            cmd.add_argument("--scope", required=True)
            cmd.add_argument(
                "--decision", required=True, choices=("approved", "rejected")
            )


def host(p, base, key, payload):
    fields(payload, "schema operation data")
    ensure(payload["schema"] == "direction/1.0", "command version")
    if payload["operation"] == "brief":
        return propose(p, base, key, payload["data"], "host")
    if payload["operation"] == "feedback":
        return feedback(p, base, key, payload["data"])
    raise PermissionError("unsupported delegation")


def read_input():
    raw = sys.stdin.buffer.read(65537)
    ensure(len(raw) <= 65536, "input too large")
    try:
        return json.loads(raw)
    except RecursionError as exc:
        raise ValueError("input depth") from exc


def inspect(p):
    base = p.head
    artifacts = p.snapshot(base)["artifacts"]
    info = {
        k: document(p, base, k)
        for k in (
            "brief",
            "plans",
            "choice",
            "research",
            "constraints",
            "audit",
            "feedback",
        )
        if "direction." + k in artifacts
    }
    scopes = [plan_scope(p, base, k) for k in range(2)] if "plans" in info else []
    if "audit" in info:
        scopes.append("originality:" + fingerprint(info["audit"]))
    return {"base": base, "scopes": scopes, "records": info}


def direction_command(root, a):
    with Project(root, a.project, owner(a.project)) as p:
        if a.verb == "inspect":
            return inspect(p)
        if a.verb == "review":
            ensure(
                a.scope in inspect(p)["scopes"]
                or a.scope == "sources:" + fingerprint(read_input()),
                "review scope",
            )
            p.approve(a.base, a.scope, a.decision)
            return {"decision": a.decision, "revision": a.base}
        if a.verb == "compose":
            rev = commission(
                p,
                a.base,
                a.request_id,
                a.choice,
                read_input() if a.sources else [],
                a.draft,
            )
        else:
            rev = host(
                p,
                a.base,
                a.request_id,
                {"schema": "direction/1.0", "operation": a.verb, "data": read_input()},
            )
        return {"revision": rev}


def local_proposal(p, base, key, prompt, *, provider=None, approved_digest=None):
    """Optional trusted local adapter. No discovery or network fallback.

    The operator's provider runs the model with its own resource isolation.
    It receives no project handle, tools or authority. Only a proposal can return.
    """
    import re
    import time

    p.need("WRITE_SCORE")
    p._base(base)
    if not provider or not approved_digest or provider.model_digest != approved_digest:
        raise PermissionError("local model disabled")
    ensure(
        re.fullmatch("[a-f0-9]{64}", approved_digest)
        and isinstance(prompt, str)
        and len(prompt) <= 2048,
        "model budget",
    )
    deadline = time.monotonic() + 15
    data = provider.generate(prompt, max_tokens=512, deadline=deadline)
    ensure(
        time.monotonic() <= deadline and isinstance(data, bytes) and len(data) <= 4096,
        "model output budget",
    )
    proposal = json.loads(data)
    return propose(p, base, key, proposal, "local-model", model_digest=approved_digest)
