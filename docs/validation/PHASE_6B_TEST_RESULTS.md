# Phase 6B | measured results and qualification limits

16 December 2026. Windows 11 x64 build 26300, Python 3.14.4, 48 kHz stereo print. Seed 710 through 724 by cue. Base 262a73c. The [machine ledger](PHASE_6B_ACCEPTANCE.json) preserves open decisions. See the [implementation guide](../implementation/PHASE_6B_CINEMATIC_STUDIO.md) for scope and listening instructions.

## Local checks

| Check | Outcome |
|---|---|
| Locked sync, doctor, demo, wheel | PASS. Offline doctor, new demo, wheel 0.5.0. Also created, composed and rendered the three-voice CLI example |
| Ruff, format, mypy | PASS. 92 files formatted, 41 source files in the incremental mypy check |
| Locked unittest | PASS. Baseline 69 in 37.546 s. Final 79 in 42.121 s. Local commit-to-reader p95 14.8811 ms. The store fixture covers 10,000 durable events with duplicate and disconnect |
| Research and document regression | PASS. Earlier research unchanged. Probe, 35 mappings, 119 private Phase 6 production files and 50 prior review clips verified |
| Musical fixtures | PASS for the exercised cases. R03, R07 and [48 normalized timing hashes](PHASE_6B_GROOVES.json). [Source matching and replay](PHASE_6B_CONTROLS.json) |
| Prior eight | [R08 repeat](R08_PHASE6B.json) at 44.1 and 48 kHz. Existing Q3 bass −7.30 and cello +10.63 cent findings retained |
| New voice trials | [519 per rate](PHASE_6B_RATE_TRIALS.json). Rerender after clearing the decoded cache, CC11 attenuation, three dynamics, endpoints, applicable bend and position changes. No zero-velocity sample trigger simulated |
| Tuning | [94 selected roots](PHASE_6B_ROOTS.json). 68 inside ±5 cents, 19 outside and 7 without adequate peak evidence. The upright C2 soft take's low-band estimate is −114.73 cents. Stronger upper partials near 195 and 260 Hz indicate that fundamental selection is ambiguous. Do not automatically retune from that estimator |
| Meter | [10 generated EBU subset vectors](PHASE_6B_METERS.json) passed. Prior approval fixture repeated in a disposable copy. 14 corruptions denied, no exported file. No participant ratings |
| Production | [45 measured prints](PHASE_6B_PRODUCTIONS.json). All −23.0 LUFS as reported to 0.1 LU, true peaks −11.2 to −1.5 dBTP. Worst flat versus grouped null −140.31 dBFS peak. Stereo correlation 0.871–0.986, crest 14.44–24.70 dB. Relatively narrow stereo warrants listening |
| File audit | [1,383 package files](PHASE_6B_AUDIT.json) hashed and compared. 15 primary masters checked in Listen. 36 blind files with three repeat pairs and [16 separate recognition probes](PHASE_6B_HOOKS.json). All 45 master hashes distinct |
| Recovery | [T15 serial run](PHASE_6B_SERIAL.json) interrupted at poll 81 before publication, reopened and rerendered. Graph, stems, masters and scores matched both previous T15 versions. Native worker interruption at 36,864 of 7,680,000 bytes also preserved the head and reproduced PCM ee9765583fdcbe7c3d78064b15f9225db67e60bfbcd2c57c197b8bd3a65e1200 |

## Measured cost

[Voice bench](PHASE_6B_INSTRUMENTS.json) used the same eight instrument studies in each thread pool. Empty decoded cache and warm repeat took 0.686/0.440, 0.457/0.297 and 0.379/0.282 seconds respectively for one, two and four workers. All result digests matched. OS file caches were uncontrolled. These are offline instrument trials.

The dedicated T15 repeat used one serial renderer. After the cancellation, source verification took 0.357 s. The original took 31.445 s inside the renderer, 27.828 s of Python process CPU, 36.293 s including service validation. Reusing 31 seats reduced those figures to 10.694, 7.984 and 15.427 seconds. Peak Python process working set was 632,643,584 bytes including orchestration, cancellation and both prints. This excludes external processes, OS caches and drivers. The initial T15 under concurrent production load took 146.675 s in the renderer. No real-time or minimum-machine inference. Source WAV payload totals 320,943,806 bytes. Private packages, independent projects and caches consume additional local disk.

## Musical and technical evidence

These are sounding seat counts over each full primary cue. Duration excludes its separate four-second drain. All rows met minimum part counts and time tests. A technical pass cannot resolve the instrument, interpretation or panel conditions in the [benchmark specification](PHASE_6B_BENCHMARK_SPECIFICATION.md).

| Cue | Music s | Seats | Contacts | dBTP | Status and remaining evidence |
|---|---:|---:|---:|---:|---|
| T01 entrance | 80.000 | 14 | 1748 | -8.2 | FAIL. Two modal seats fail authenticated regional requirement. Hook, fills, arrival, density and gain control measured. No chant. Independent assessment blocked. |
| T02 menace | 65.455 | 8 | 432 | -5.5 | PARTIAL. Low pulses, horn replies and shortened gates. Register contraction and low-cell transformations need musical review. |
| T03 dance | 90.000 | 12 | 2119 | -9.2 | PARTIAL. Kick grid and two stops. Thavil and Dholak are models. No approved groove or dancer result. |
| T04 lyrical | 96.000 | 7 | 508 | -7.2 | PARTIAL. Oboe, strings and sparser passages. True exposed legato unavailable. Contour transfer undemonstrated. |
| T05 pursuit | 82.465 | 12 | 1470 | -6.8 | PARTIAL. 140 to 132 to 148 BPM and six-step motor against quarters. Accent and restart clarity need review. |
| T06 devotion | 76.364 | 7 | 616 | -4.4 | PARTIAL. Drone with 28 bars of provisional cyclic figures. No locality or religious context clearance. |
| T07 romance | 68.571 | 6 | 373 | -4.6 | PARTIAL. Breath-limited flute and string replies. A/B recall, intimate phrasing and audible breath spaces unverified. |
| T08 suspense | 66.667 | 6 | 135 | -9 | PARTIAL. Evolving drone, pulse and swells with 1.667 s stop. Tail perception unreviewed. |
| T09 epic | 92.308 | 17 | 1567 | -6.3 | PARTIAL. Four brass types, independent string lines, winds, timpani and tonal-center shift. Three convincing handoffs and section realism unverified. |
| T10 fusion | 77.143 | 10 | 1249 | -8.9 | PARTIAL. Opening eight bars omit electronic family. Parai and Dhol models lack authenticated practice. |
| T11 hindustani | 80.000 | 5 | 407 | -5.4 | PARTIAL. Seven 16-beat cycles and 77 meend events. No independently measured slide or verified Bhupali grammar. |
| T12 carnatic | 80.000 | 6 | 877 | -1.5 | PARTIAL. Sixteen eight-beat cycles and 89 gamaka events. Pickup, cadences and three distinct reviewed shapes unresolved. |
| T13 pop | 97.778 | 9 | 1220 | -10 | PARTIAL. Verse, pre, chorus and changed return with different harmonic rates. Singability and recognition untested. |
| T14 club | 90.000 | 10 | 1161 | -11.1 | PARTIAL. Two eight-bar builds, break, returns, kick and sub automation. Perceived second-drop change and small-system balance unreviewed. |
| T15 panorama | 120.000 | 32 | 4318 | -3.6 | PARTIAL. 32 seats and nine families. Chenda six-division grid and four-beat anchors meet at bar starts. Cross-tradition idiom, handoffs and fatigue unreviewed. |

For each cue, [the manifest](PHASE_6B_PRODUCTIONS.json) captures the immutable score and master identifiers, receipt and file-manifest hashes, change reason, frame count, note count, ports, freeze count, pauses, residual, correlation, bands, crest, peaks, CPU and wall time. The three mono spectral shares use one-second Hann windows split at 120 and 2500 Hz. Band shares, maximum sample step and dry activity above −60 dBFS are diagnostics, not proof of separation or perceptual continuity. A second plan changes rhythm and contour. Selection by alternating index ensured both strategies were heard in the study design. No blind winner is recorded.

### Telugu mass | T01

At 144 BPM the 48-bar score ends at frame 3,840,000. Two separate model players, sampled bass drum and snare, kick, trumpet, trombone, horn, sub, lead, cello, violin, pad and riser form the arrangement. The first eight bars hold back seven seats that enter by the climax. Answer, inversion, compressed build and return transform the motif. The lead and brass provide the instrumental answer. No claimed chant.

The measured onset rate went from 8.6875 to approximately 13.167 per beat, up 51.56%. Removing excess attacks without changing the faders yielded 7.75. No applied gate or tail intersects [2540000,2560000). After the first master showed −60.18 dBFS, tapering the direct and return paths before the stop allowed the high-pass filter to settle. Final peak −138.47 dBFS. The first sample above −60 dBFS arrived 0.0625 ms into bar 33. This is a measured aggregate onset, not isolated brass latency calibration. The bar 31 correction changed dry samples only from frame 2,400,001 through 2,490,369 and preserved 13 other stems. Exact old master recovered. The regional authentication condition explicitly fails.

## Reproduce and interpret

Run the [locked commands](../implementation/CORE_INFRASTRUCTURE.md) and [contributor checks](../../CONTRIBUTING.md). Use the approved station for optional audio. The following PowerShell checks require existing private sessions and files. They regenerate the audit and deterministic probe data. Timing and platform receipts should be written only during a new approved measurement run.

```powershell
$env:PYTHONPATH = 'src'
$env:OPENBLAS_NUM_THREADS = '1'
python -m tests.cinema_verify
python -m tests.cinema_rates
python -m tests.cinema_pitch
python docs/validation/check_phase6.py --private
```

For fresh reproduction use an isolated checkout with the exact bank, runtime and tools. Run tests.cine_lab, tests.cinema_lab with cue numbers 1 through 15 and then 1B through 15B, tests.cinema_package with T01 through T15 and T01B through T15B followed by blind, tests.cinema_hooks, tests.cinema_controls and tests.cinema_serial via python -m. The controls also require the original LanternRiver session. Preserve the earlier receipts, retention policy and revision IDs. A new database has its own identifiers and ledger timestamps even when the music matches.

The six hosted configurations test locked code and receipt invariants. They do not run the optional private sample lab. Full production audio on Linux, macOS, Python 3.12 and other devices remains untested. Earlier pushes 6f4743d, e6472fa and c2bf849 encountered cancelled macOS jobs. See the final post-push receipt in renders/Cinema/HANDOFF.json for final commit and job status.
