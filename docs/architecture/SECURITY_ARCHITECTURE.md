# Security, privacy and rights

Treat sessions, media, tool results, model text, downloaded packs and plugins as untrusted. Parse data only. No autorun, shell escape, embedded project script or grant derived from a prompt. Validate size, nesting, decoded duration, archive paths and resource budgets before ingest. Resolve paths under approved roots and reject escaping links. Use opaque handles for clients.

## Access policy

Deny by default. Issue short-lived grants bound to actor, project, operation, resource and revision. READ_PROJECT excludes secrets and unrelated files. WRITE_SCORE and WRITE_AUDIO permit staged candidates. IMPORT_ASSETS and EXPORT_FILES require approved roots and rights. CONTROL_PLUGINS applies only to approved hashes. RUN_EXTERNAL_DAW, NETWORK_RESEARCH and DELETE_ASSETS each need explicit approval for the exact destination or targets. Confirm overwrites and release separately. Recheck grants at publication. Expired, replayed or altered approvals fail closed.

Bind local services to loopback with session authentication, origin checks and anti-forgery protection. Optional server mode requires TLS, per-project ACLs, quotas, encrypted storage and audited grants. Keep keys in OS credential storage. Disable uploads and telemetry by default. Explain that an external host may process anything returned to it. Share redacted metadata unless content transfer is approved.

## Native code and recovery

Fingerprint before loading. Run approved scans in disposable restricted processes with a ten-second initial watchdog, deny network and unrelated filesystem access where enforceable, log actual isolation and quarantine hangs or crashes by hash. Unknown or changed binaries require review. Process separation alone cannot contain malicious code. Where isolation is unavailable block untrusted execution. Reload last accepted state after failure.

Keep audit records of actor, scope, digest, decision and time without prompts or secrets. Recheck the [rights ledger](../licensing/LICENSING.md) on import, derivative creation and export. Test revoked grants, offline restore, lost worker and corrupted archive.

[Acceptance tests](../planning/ACCEPTANCE_CRITERIA.md) · R29, R34 · [Decisions](../decisions/README.md)
