# Phase 3 verification | 2026-12-16

Local Windows AMD64, CPython 3.14.4, SQLite 3.50.4 and uv 0.11.6. At f7d4c60 the final local software suite passed 23 tests in 11.165 seconds. Ruff checks, formatting and mypy passed on src, with lint and formatting also on tests. A separately installed wheel ran the demonstration and reopened five revisions with 20 events. The [six CI jobs](https://github.com/kissu06101997-oss/AI-Music-Director/actions/runs/49737775439) passed the same suite, demo and documentation check on GitHub-hosted Windows, macOS and Ubuntu with Python 3.12 and 3.14.

| Test module | Count | Evidence |
|---|---|---|
| test_contracts | 2 | R32 all 34 definitions meta-validated and exercised for valid input, invalid input, unknown field, future version, migration and canonical round-trip. R05/07 rational frame positions and musical clocks |
| test_store | 5 | R20 replay 10000 unique events plus duplicate publication and overlapping reconnect, same ordered hash. R26 100 edits and 100 restores, rollback and abrupt process exits before and after publication. R29 grants, traversal, missing and corrupt files |
| test_jobs | 5 | R02 cycle rejected without dispatch, 100 retries of the same submission, two jobs published once each. Killed worker recovered on attempt two. Cancellation, stale lease, approval and retry cap verified |
| test_cli | 3 | R26/29 command lifecycle, machine report, archive readback and secret exclusion |
| test_recovery | 8 | Failed initial publication, hard link refusal, expiry, non-human approval denial, offline worker, collision rollback, stale output, scoped saves with 100 retries and nested contract violations |

## Latency investigation

The [first Windows CI run](https://github.com/kissu06101997-oss/AI-Music-Director/actions/runs/49737394211) failed R20. Python 3.14 recorded 122.03 ms at p95 using a pre-commit timestamp and a rollback journal. This included disk commit time. New projects use WAL. The corrected benchmark records local writer commit return and subscriber callback separately, matching IDs for 100 events on a separate connection and reader thread. Delivery before commit return is counted as zero elapsed. Sorted sample 95 measured **15.7893 ms** locally against the unchanged 100 ms ceiling. Do not compare those two numbers as a controlled speedup. No network latency measured.

## Reproduce

Follow [setup](../implementation/CORE_INFRASTRUCTURE.md) and [contributor checks](../../CONTRIBUTING.md). The preserved report SHA-256 and Phase 2 probe passed. The [machine-readable example](phase3-demo.json) records the initial successful installed CLI run. IDs and log hashes vary across runs. Compare the changed list, restored state, worker outputs and artifact fingerprints. No external host, browser, plugin, audio device, licensed software, non-desktop OS or professional session has been qualified.
