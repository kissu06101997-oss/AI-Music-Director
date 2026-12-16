# Phase 5 readiness | 16 December 2026

**CONDITIONAL GO for an owner-authorized Audio Laboratory.** The first measured reference path works on Windows. No production milestone has been implemented or signed off. Obtain explicit approval before production. Resolve lab access, isolation and rights before claiming a complete ensemble. [Copy-ready implementation prompt](../implementation/PHASE_5_PRODUCTION_PROMPT.md).

## Baseline and scope

Clean main at 3266313becdc123c0b529bd8ab93787b343add40 matched origin/main. The [Phase 4 CI run](https://github.com/kissu06101997-oss/AI-Music-Director/actions/runs/49743981676) passed. Reviewed prior research, plans, decisions, interfaces, R03 and R07. Locally reran all 42 tests on Windows AMD64 CPython 3.14.4 before changes in 17.412 s. R20 p95 was 14.7459 ms. The suite regenerated both musical reports in memory against the preserved files. Documentation, Ruff, formatting, mypy and Phase 2 probe passed. Prior research and R03/R07 files are unchanged. No source package, lock, test, dependency or version changes. Application remains 0.4.0.

The previous Three.js room design had no shared per-instrument checkpoint schema. No dedicated twin research report, approved eight-instrument content set, measured native callback or tested plugin fault matrix existed. [Research and technology matrices](../research/PHASE_5_READINESS_RESEARCH.md) distinguish published capabilities, design assumptions and local evidence. See [software and asset licensing](../licensing/PHASE_5_DEPENDENCIES.md).

## Measured evidence

1. **Timing and stems.** Run uv run --locked python docs/validation/phase5_probe.py. The standard library and existing timing helper place five synthetic markers across a tempo change in two mono PCM16 WAVs. One path has 137 inserted delay samples, removed by the probe. At 44.1 and 48 kHz both files matched their respective analytical onsets exactly, with zero residual alignment error. Block sizes 64, 257 and 1024 generated identical per-stem files within each rate. The unity sum had the expected amplitude. A 960 PPQ projection before conversion moved a fractional position by up to 3 and 4 samples respectively. This is arithmetic and WAV evidence only. [Results](PHASE_5_PROBE.json) and [source](phase5_probe.py).
2. **Sample-based instrument.** [R03 piano fixture](../../tests/corpus.py) → ordinary Phase 4 SMF → portable FluidSynth 2.6.4 → FreePats Upright KW small SF2 → stereo PCM16. Chorus and reverb disabled. Three independent invocations per rate yielded matching PCM hashes at each rate. Repeating the entire experiment reproduced the report. No DAW, device, cloud or system installation was required. [Raw results and executable hashes](PHASE_5_PIANO.json) and [source](phase5_piano.py).

| Rate | Frames | Maximum absolute PCM16 value | First frame above 32 counts | Repeats |
|---|---|---|---|---|
| 44100 | 203776 | 3584 | 95 | 3/3 identical |
| 48000 | 221184 | 3586 | 96 | 3/3 identical |

The threshold crossing is a waveform observation, not isolated algorithmic latency. File length includes renderer behavior beyond the final key release. Neither count establishes correct tail handling. The bank is a sampled upright, not a grand. No listening panel, full per-note onset, tuning, automation, dry/wet isolation or device verification. The probe fails on gross silence or full-scale peaks. Compare the three PCM digests independently to assess repeatability.

## Reproduce the optional Windows test

The lab inputs are ignored local files, not distributed. Use the existing locked environment. Only use trusted, reviewed inputs. No download is performed by either probe.

- Obtain [official Windows archive](https://github.com/FluidSynth/fluidsynth/releases/download/v2.6.4/fluidsynth-v2.6.4-win10-x64-cpp11.zip), SHA-256 c61d0a5df1228b67efed6d7265ca51075153f6d7edb5d38bbb5fc4b806282ac4. Verify against release metadata before extraction under .local/lab5/fluid. Preserve fluidsynth-v2.6.4-win10-x64-cpp11/bin and its DLLs. Compare executable hashes to the report.
- Obtain [small FreePats SF2 archive](https://freepats.zenvoid.org/Piano/UprightPianoKW/UprightPianoKW-small-SF2-20190703.7z), SHA-256 3bd025e7c2ffa9e6f3f99215ce383c9cebbac991cfbf9be1453cdb4328ec3492. Inspect the CC0 readme. Place UprightPianoKW-small-20190703.sf2 directly in .local/lab5. The probe checks its content hash. This run used PowerShell Expand-Archive and bsdtar 3.8.9.
- From the repository root run uv run --locked python -m docs.validation.phase5_piano. Use stdout JSON for comparison. Temporary input and output files are discarded. Package versions inside the portable build beyond the published FluidSynth version are not independently established.

## Recommendation and dependencies

Keep the Python controller and immutable revision store. Propose an external FluidSynth/SF2 reference, sfizz/SFZ and open synth qualification, then native C++20 blocks and a miniaudio trial against PortAudio. Preserve rational frame timing. [Graph specification](../implementation/AUDIO_RENDERING_SPECIFICATION.md) covers live and offline execution. [Host strategy](../implementation/PLUGIN_HOSTING_SPECIFICATION.md) requires separate scanners, restricted rendering workers, state verification and quarantine. VST3 across three systems, LV2 Linux and AU macOS must each be tested. CLAP is optional.

[Capabilities](../implementation/INSTRUMENT_CAPABILITY_CONTRACTS.md), [family catalogue](../architecture/INSTRUMENT_CAPABILITY_CATALOGUE.md) and [digital twin](../architecture/DIGITAL_TWIN_INSTRUMENT_ARCHITECTURE.md) connect instrument-specific controls to acknowledged sample-time state without requiring a GPU for audio. Keep Indian packs and performance constraints separate. No universal articulation guarantee. Rights and idiomatic validation remain open for tabla and veena. Other six slots require exact patch qualification too.

Hardware planning estimates range from 4–6 cores and 16 GB for offline basic work to 64–128 GB for large sessions. Reserve 2 GB for a small test setup and at least 24.9 GB staging per hour of eight stereo float stems plus mix at 48 kHz, excluding libraries and retained versions. Actual lab input footprint was about 24.7 MB. No new library, GPU or workstation purchase is recommended on this evidence.

## Review and delivery

[Implementation milestones and reference workflow](../implementation/PHASE_5_IMPLEMENTATION_PLAN.md) order contracts, discovery, first print, native graph, hosts, devices, ensemble and qualification. [Acceptance checklist](../implementation/AUDIO_QUALITY_VALIDATION.md) and [risk register](../planning/RISK_REGISTER.md) preserve R08/09/11. Technical checks cannot certify acoustic realism. No later phase work is authorized.

Commits ed9aee2 and 187dcee added the two isolated probes and JSON evidence. 18da3f9 added research and licence matrices. cdacf38 added the design specifications, D13, traceability, risks and supplementary updates to AUDIO_ENGINE.md and INSTRUMENT_ENGINE.md. [Six CI cells passed](https://github.com/kissu06101997-oss/AI-Music-Director/actions/runs/49746812029) on Windows, Ubuntu and macOS under Python 3.12/3.14. CI covers existing software only. Both new lab experiments were run on Windows only. The handoff commit adds the plan, prompt, this report and project status. Obtain its SHA with git log -1 --format=%H -- docs/validation/PHASE_5_READINESS_REPORT.md. Final Git and CI receipt is in the owner handoff.
