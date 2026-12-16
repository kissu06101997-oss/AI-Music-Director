# System boundaries, persistence and clocks

One local project service owns mutations. CLI, MCP and authenticated HTTP translate into a common command. A scheduler reads committed jobs. Analysis and model workers return candidate data. Native workers receive immutable render plans and asset handles. Only the service can promote verified results. The browser never receives filesystem credentials.

## Storage transaction

A project directory contains a versioned SQLite index, immutable SHA-256 blobs, derived caches and portable snapshot manifests. Tables track revisions(id, parents, root), commands(actor, key, requestHash, result), jobs(inputs, lease, state), assets(hash, rights), approvals(scope, revision) and outbox(project, seq, event). The root addresses score, picture, performances, patch state, graph, spatial scene and lineage. External licensed resources use local locators plus fingerprints, excluded from portable manifests.

Stage on the same volume, verify digest, flush and atomically rename before committing references. In one transaction compare the expected head, insert revision, command outcome and outbox rows, then advance head. Repeating actor/key with identical request returns stored result. A different body conflicts. On restart check hashes, replay outbox, expire dead leases and keep unreferenced blobs until a reviewed collection. Restore creates a new head referencing old content. Back up an online database snapshot plus all reachable blobs, then test restore offline.

## Proposed wire contract

Commands require schema major/minor, project, actor from session, base revision, idempotency key, operation, scope and typed input. Reject unknown executable fields and future majors. Preserve inert namespaced extensions. Migrate a copy and retain original on failure. Example durable event:

```json
{"schema":"studio.event/1.0","project":"p1","revision":"r2","seq":"42","id":"e42","source":"mix","correlation":"j4","type":"mixer.fader.changed","sample":"96000","payload":{"track":"brass","gainDb":-1.5}}
```

Per-project sequence orders commits. Use decimal strings for 64-bit counters across JavaScript. Wall clock is audit metadata. Persist edits, approvals, licence changes, render outcomes and performance plans. Stream meters and playhead separately with sample positions and transport epoch. Reconstruct note events from the plan. Coalesce telemetry under pressure, never discard durable edits. Resume after acknowledged sequence or load a snapshot and replay its suffix.

## Deployment

Local per-user data by default. Optional dedicated server owns its own local disk and worker pool, with per-project identities, encrypted transport and explicit media transfer. Never share a live database via synced folders. Keep device monitoring local. On missing native capability offer a local job or block it. Install per OS using signed manifests, preflight disk and device tests, stage upgrades beside the prior version and restore the matching snapshot on rollback.

[Acceptance tests](../planning/ACCEPTANCE_CRITERIA.md) · R20, R26, R30, R31 · [Decisions](../decisions/README.md)

## Phase 3 implementation boundary

See [D11](../decisions/README.md) and the [implemented service](../implementation/CORE_INFRASTRUCTURE.md). The local release uses logical event and job records, per-project sequence, first-parent restore plus source ancestry and transactional keyed saves. It rejects unknown fields. Remote transport, extension namespaces, generalized command receipts, distributed execution and sample-clock telemetry remain design targets.
