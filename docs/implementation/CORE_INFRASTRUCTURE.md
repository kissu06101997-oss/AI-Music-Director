# Foundation 0.3.0

Use Python 3.12–3.14 and uv 0.11.6. From the checkout run the following on Windows, Linux or macOS.

```text
uv sync --locked
uv run --locked studio doctor
uv run --locked ruff format --check src tests
uv run --locked ruff check src tests
uv run --locked mypy src
uv run --locked python -m unittest -v
uv run --locked studio demo first-proof
uv build --wheel --no-build-isolation
```

Use a new demo name per run. The first sync needs package access or a populated cache. After installation the console works offline. The package uses src/studio and setuptools. The wheel carries contracts.json. Maintain Python dependencies through pyproject.toml and uv.lock, reviewing version, hash and licence changes before upgrades. CI runs on both endpoint Python versions across three OS families. Mypy checks annotated code and bodies of unannotated functions. This is an incremental type baseline, not strict coverage.

## Contracts

[34 definitions](../../src/studio/contracts.json) use JSON Schema 2020-12 with local references. Select the named definition through studio.contracts.check. make inserts the version, encode emits sorted compact JSON rejecting non-finite numbers, decode parses, migrates and validates. See [fixtures](../../tests/fixtures.json) for every kind. Only the pre-release 0.9 envelope with unchanged fields upgrades to 1.0. Nested documents must already match their declared version. Reject unknown fields and unknown versions. No extension namespace is enabled yet. Add migrations on copies with negative, future-version and round-trip tests before changing a contract. No prior production database format exists.

## Service surface for adapters

The Python 0.3 boundary is local. Resolve identity and workspace outside the request. Construct Project with a service-issued Grant. Bind calls explicitly as follows. Never reflect arbitrary method names or forward CLI arguments.

| Consumer | Interface | Response and constraints |
|---|---|---|
| Codex, Claude Code, Antigravity skills and MCP | inspect snapshot(rev), propose save(base, changes, request_id=key), Queue.submit(base, specs) | revision ID or job IDs. Reject stale or denied work. No independent host kernels |
| HTTP and web DAW | history(), compare(a,b), snapshot(rev), Queue.jobs(), approve(base,scope) | immutable IDs and JSON values. Require separate human identity and transport authentication |
| WebSocket and 3D | events(after,kind,correlation), subscribe(callback,stop,after) | [ordered replay](EVENT_SYSTEM.md). No invented playback or render telemetry |
| Native audio | render/1.0, plugin/1.0, performance/1.0, asset/1.0, mixer/1.0, spatial/1.0 | future isolated worker receives a validated plan and approved handles. Result requires verification before publication |

These are bindings for future implementations. No remote listener, transport server, executable plugin scanner, audio callback or host package ships. Keep scanner processes separate, deny arbitrary scripts and network by default, require approved binary hashes and a watchdog before native execution.

## Trust boundary

Only trusted local software may import the service and issue grants. The CLI assumes the OS user owns the workspace. An in-process Python caller or someone able to edit SQLite can bypass application controls. Never expose raw DB, internal helpers or owner() to clients. Ten named permissions in store.CAPS cover project read, score/audio writes, import/export, plugins, DAWs, network, deletion and approvals. Unimplemented operations have no dispatch route. Grants bind project, actor, expiry and capabilities. A revision or artifact restriction narrows writes to save only. Reads still cover the whole project. The CLI emits JSON error logs without arguments. Keep secrets out of metadata and asset names too.
