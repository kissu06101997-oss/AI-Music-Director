# Universal agent connection

The studio is a server. Local stdio MCP and CLI are first clients of the same typed command service. A versioned HTTP surface accepts commands, retrieves job or revision snapshots and streams events via WebSocket. These are proposed studio operations, not existing host APIs. Negotiate protocol and tools at connection, pin a tested SDK and reject unsupported write versions.

| Proposed studio.* operations | Minimum scopes |
|---|---|
| inspect_environment, get_status, get_events | READ_PROJECT with filtered environment |
| create_project, create_spotting_sheet, create_music_brief, compose_cue, orchestrate_cue, revise | WRITE_SCORE within workspace, plus scopes for affected domains |
| import_media, analyse_film | IMPORT_ASSETS for ingest, READ_PROJECT for local analysis and WRITE_SCORE for saved annotations |
| perform_part, render_cue, mix, render_spatial, master | WRITE_AUDIO and CONTROL_PLUGINS when needed |
| review, export | READ_PROJECT for inspection, separate signed human approval for acceptance, EXPORT_FILES for delivery |

Each CLI verb maps one-to-one, e.g. studio cue compose → studio.compose_cue. Return a typed job receipt or structured invalid_input, stale_revision, denied, unavailable or retryable error. Long tasks return immediately. Poll status or resume by sequence. A retry uses the original command key. Cancellation requires ownership. No arbitrary command field.

Package thin Codex, Claude Code and Antigravity guides with connection configuration, preflight, allowed tools, example fixture, approval stops and recovery. A reusable skill reads capabilities, proposes a scoped change, previews, waits for human approval, renders and reports artifact IDs. Generic clients can use discovery or CLI JSON. Test each host version separately. Record unsupported features rather than simulating tool success.

[Acceptance tests](../planning/ACCEPTANCE_CRITERIA.md) · R27, R28 · [Decisions](../decisions/README.md)
