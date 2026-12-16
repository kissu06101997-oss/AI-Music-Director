# Phase 6 test results | 16 December 2026

## Revisions and environments

Owner-approved start 997ebca632942e6ff589cf8a7f135b62b170af8d matched origin/main. [Baseline CI](https://github.com/kissu06101997-oss/AI-Music-Director/actions/runs/49770765863) passed 6/6. Local baseline passed 54 tests in 29.329 s. Offline doctor, fresh CLI demo, rights denial and [eight instruments at both rates](R08_PHASE6.json) passed.

Local Windows 11 AMD64, Python 3.14.4, SQLite 3.50.4, MSVC C++20 and external FFmpeg/FFprobe 9.0.1. Runtime [19b8865](https://github.com/kissu06101997-oss/AI-Music-Director/commit/19b8865114beaca95d63e00e3b647e2a45e58220) passed 68 tests in 39.375 s. With final lab and export coverage at [394c9ef](https://github.com/kissu06101997-oss/AI-Music-Director/commit/394c9ef73b3d3a815a660f088691d12405365ebc), **69 tests passed in 37.190 s**. [Names, reprints, cancellation and format tests](PHASE_6_REGRESSION.json). No Python dependency or project version change.

[Runtime CI](https://github.com/kissu06101997-oss/AI-Music-Director/actions/runs/49816601983) passed all six configurations. [Lab revision CI](https://github.com/kissu06101997-oss/AI-Music-Director/actions/runs/49817378833) passed the expanded suite on all six configurations. [Recorded jobs](PHASE_6_CI.json) identify each runner and result. See the handoff receipt for the last documentation push. The matrix runs Windows, Ubuntu and macOS on Python 3.12 and 3.14 with the native console test. Controlled plugin labs run on 3.14. Local media, the approved Windows banks, pinned mastering tools, human panels and physical devices are outside hosted CI. No local macOS, Linux, Python 3.12 or 3.13 run. No full bank or master print was qualified on other platforms. Prior intermediate jobs that queued or cancelled count as no result for those commits.

Locked sync, Ruff check, formatting of 73 source/test files, mypy on 33 source files, doctor, demo phase6final, wheel build, documentation inventory, research digests, project reopen/rollback and FFmpeg tone probe passed. The probe measured −21.11 LUFS and −21.07 dBTP on its separate smoke fixture. The operator guide was exercised through project creation, draft, print, mix, inspection, eight-note cello proposal and validation on Phase6GuideProof, five revisions and 223 events.

## Acceptance evidence

| Gate | Observed result | Scope |
|---|---|---|
| R01 | [LanternRiver](PHASE_6_ACCEPTANCE.json) accounts for all 21 roles with 14 active, seven justified skips, job digests and reviewers. 335 events, ten revisions | Passed task accounting. Roles run deterministic functions |
| R02 | [Director tests](../../tests/test_director.py) reissued one proposal 100 times and observed exactly three completed planning tasks in total. [Queue tests](../../tests/test_jobs.py) killed a leased worker, recovered on attempt two, rejected cycles and stopped after two retries | Passed local queue and Director-path checks. Actual worker death exercised the shared queue |
| R03/R07 | [20 round trips](R03.json), [100 stress cases](R07.json) compiled twice, zero stuck notes, cross-note bends and lost endpoints. Explicit channel exhaustion | Reports regenerated in memory and compared. Each new production also passed MIDI and MusicXML import of its projections |
| R04 | [10/10 planted transpositions, 0/20 unrelated flags](R04.json) with seed 2006. Matched across bar boundaries even with altered rhythms. Source and disposition checks blocked missing or stale authorization | Passed synthetic screen and workflow checks. One underlying planted melody. No real protected reference or legal clearance assessment |
| R06 | Four ensemble configurations across three traditions and a mixed study, eight player strategies, range negatives, tonic, cycle, swara, bol, gesture, attack, bow and symbolic breath checks. [30 excerpts](PHASE_6_PANEL.json) | **Open** for real performers and musical adjudication. Q3 tuning deviations remain |
| R08/R09 | 16 offline recalls. Eight local controlled VST3/CLAP instrument cases and two VST3 effect cases rerun with zero controller exits. All eight dry mute/solo checks passed. Interrupted worker after partial PCM, identical retry, zero partial publication | [Local regression](PHASE_6_REGRESSION.json) supplements prior controlled matrix. General containment, live streaming and physical R11 remain unqualified |
| R12 | [12/12 planted faults](R12_PHASE6.json), three each of clip, silence, inversion and offset localized within 4,800 frames at 48 kHz. Exact offsets −31, +11 and +47 frames recovered. [Two blinded sets](PHASE_6_PANEL.json) within 0.2 LU with 20% hidden repeats | Technical exercise passed. **Open** for two engineers’ timed reviews |
| R15 | Eight-track automated graph reopened and reprinted. Peak reduction factor 0.24, room and foreground/bed buses retained. Linear bus sum residual −156.81 dBFS peak against limit below −90. Repeated premaster PCM and master identical. Disabling ducking changed Bed in native fixture | Passed local stereo exercise. Broadcast readback below |
| R19 | [All 10 chosen vectors](R19_METERS.json) passed. [14 damaged records](R19_EXPORTS.json) blocked export, no files written, approved positive control succeeded | Passed selected local profile. Vectors are generated from [EBU Tech 3341 Table 1](https://tech.ebu.ch/docs/tech/tech3341.pdf), cases 1–5 and 15–19. ±0.1 LU or −0.4 to +0.2 dBTP. No independent laboratory certification |
| R25 | [Comparison](PHASE_6_COMPARISON.json) and [isolation](PHASE_6_ACCEPTANCE.json) show 16 changed cello notes, seven unchanged part and corresponding independent stem hashes. Stale approval denied. Restoration exact, both fixture decisions retained | Passed private workflow. Disposable database copy only for synthetic decisions |
| R20/26/29/34 | 4,472 recorded native actions replayed across seven instruments. Digest-bound outputs, denied authority, lease recovery, restricted inputs and revision lineage exercised | Offline evidence. Piano SMF has no sample telemetry. No live or OS sandbox guarantee |

## Candidate readback

All are 48 kHz, stereo, 24-bit PCM WAV. A separate 192,000-frame tail follows the programme in each file. The selected broadcast target is −23 ±0.5 LUFS and at most −1 dBTP. [Machine record](PHASE_6_ACCEPTANCE.json) includes hashes, worker identity, counts, filters and QC. [Files](PHASE_6_FILES.json) records SHA-256 for 119 private files. Readback checks covered the container, decoded PCM length, rails, measured loudness and true peaks. The conditional limiter did not engage.

| Candidate | Programme frames | Notes | Integrated LUFS | True peak dBTP | Bus sum residual dBFS peak |
|---|---:|---:|---:|---:|---:|
| LanternRiver | 5,760,000 | 888 | −23.0 | −5.6 | −156.81 |
| LanternRiver revised | 5,760,000 | 888 | −23.0 | −5.5 | −156.81 |
| GlassKites | 1,772,308 | 183 | −23.0 | −9.6 | −162.83 |
| RainSteps | 2,094,545 | 162 | −23.0 | −4.8 | −157.39 |
| MorningBird | 1,645,714 | 116 | −23.0 | −5.7 | −156.74 |

LanternRiver dry reference measured −29.3 LUFS and −12.1 dBTP. The cello change spans frames [1920000, 2880000). Unchanged note data outside bars 17–24 and identical cello PCM before 40 s and after 62 s were verified, allowing two seconds for release. Dependent processing and global trim can affect other positions in the final mix. Master SHA-256 after restoration is `4ed2d16b6f9db72e5e45365fc55ae9d6b92370c98ed6af7bde5bc3a8cacb30f2`.

## Reproduction

Use a fresh demo identifier and fresh scratch paths. Follow the [operator guide](../implementation/PHASE_6_MUSIC_DIRECTOR.md) for local builds. The public ledger check works without media. The private check verifies another 50 panel clips. Keep generated sessions and the coordinator key outside Git.

~~~text
uv sync --locked
uv run --locked ruff check src tests
uv run --locked ruff format --check src tests
uv run --locked mypy src
uv run --locked python -m unittest -v
uv run --locked studio doctor
uv run --locked studio demo another-proof
uv build --wheel --no-build-isolation
python docs/validation/check_docs.py
python docs/validation/probe.py
python docs/validation/check_phase6.py
git diff --check
~~~

On the approved workstation only, from a checkout with the original assets and controlled test headers available, run the following as needed.

~~~text
python docs/validation/check_phase6.py --private
uv run --locked python -m tests.interrupt_lab
uv run --locked python -m tests.mute_lab
uv run --locked python -m tests.host_lab
uv run --locked python -m tests.instrument_lab
uv run --locked python -c "from tests.meter_lab import measure; assert all(v['passed'] for v in measure()['cases'])"
uv run --locked python -c "from tests.phase6_lab import run,Path; run(Path('sessions/Repeat6'),Path('renders/Repeat6'),True)"
uv run --locked python -m tests.review_lab renders/Repeat6 renders/Repeat6Review
~~~

The production lab uses private owner privileges to collect working artifacts for review. A separate throwaway copy exercises approved and rejected decisions and forced bad QC after consent. No panel votes are synthesized. Render identifiers, job times, randomized listening order and container metadata may vary. Compare decoded samples and qualified measurements separately from those identifiers.
