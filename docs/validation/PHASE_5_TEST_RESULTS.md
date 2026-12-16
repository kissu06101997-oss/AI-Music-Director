# Phase 5 validation | 16 December 2026

## Regression and build

Baseline b501d66 passed 42 tests before edits. [All readiness jobs](https://github.com/kissu06101997-oss/AI-Music-Director/actions/runs/49747207978) passed. Two initial Phase 5 pushes exposed missing examples in the existing contract matrix. Commit 930beb7 supplied seven examples, preserving the previous assertions. The later [native graph run](https://github.com/kissu06101997-oss/AI-Music-Director/actions/runs/49751824538) and [integrated service run](https://github.com/kissu06101997-oss/AI-Music-Director/actions/runs/49753630049) each passed all six jobs.

Windows 11 AMD64, CPython 3.14.4, uv 0.11.6 and MSVC x64. The completed local implementation suite passed **51 tests in 30.793 s** with R20 local p95 15.3972 ms. The suite includes R03's 20 musical fixtures and R07's 100 double compilations. Archived Phase 1 and Phase 4 research, R03 and R07 stayed unchanged. Ruff, format check, mypy, document checks, integrity probe, diff checks and offline wheel construction passed. Inspected the wheel for three C++ sources and the JSON locks. Exercised the [CLI walkthrough](../implementation/PHASE_5_AUDIO_LAB.md) from score import through verified export. Run from the repository root.

~~~text
uv sync --locked
uv run --locked ruff check src tests
uv run --locked ruff format --check src tests
uv run --locked mypy src
uv run --locked python -m unittest -v
python docs/validation/check_docs.py
python docs/validation/probe.py
git diff --check
~~~

## Dedicated evidence

| Gate | Measured result | Scope |
|---|---|---|
| [R08](R08.json) | Eight patches × two rates. Original and two independent reprints identical for every tuple. Removing CC11 changed every PCM hash. Missing presets rejected without score changes | Windows local approved paths, restored score and maps. [Piano pedal test](R08_PIANO.json) additionally changed release length. Six readiness prints reproduced exactly |
| [R09](R09.json) | Ten effect tuples. Three OS VST3 processor fixtures, Linux LV2 and macOS Apple AU, each at 44.1 and 48 kHz. Controlled worker exit 77 and watchdog stall for each. Zero controller exits. Reopened quarantine denied retry. Explicit fixture clearance, fresh process, matching processed buffer | [Hosted logs](https://github.com/kissu06101997-oss/AI-Music-Director/actions/runs/49752605000). VST3 stereo parameter point 137, LV2 mono block control, AU mono low-pass impulse. Fault injection at the worker boundary before DSP. No arbitrary-plugin, plugin-internal crash, opaque-state, AUv3 or instrument MIDI certification |
| [R11](R11.json) | Offline repeats verified. Device build and WASAPI inventory succeeded. Capture, drops, drift, compensated offset and live callback p99 unmeasured | No dedicated digital return exposed. Zero recorded minutes. Microphones were left untouched |
| [Audio](PHASE_5_AUDIO.json) | Independent FFprobe header check and FFmpeg float decode matched all PCM hashes across both nine-file sets. 4,032,000 frames at 48 kHz, L/R, BWF reference zero, 80 s music plus 4 s tail. Both sums differed from independent double accumulation by −162.56 dBFS peak | Final two seconds silent on every file. No NaN, infinity, clipping or unexpected quiet windows under the defined tests. Fault tests inject full scale, NaN and infinity |
| [Revision](PHASE_5_REVISION.json) | 16 Cello attacks changed from normal to accent in bars 17–24. Seven unchanged score parts and retained WAV hashes. Changed cello left-channel difference RMS −36.12 dBFS. No difference before 1,920,000 or after 2,880,000 plus 96,000 release frames | Verified snapshot restore and retained artifacts. Independent bright synth rebind test changed PCM with a fixed score. Six revisions and 66 events validate in the reference project |
| [Twin](PHASE_5_TWIN.json) | 1,183 acknowledged native actions. Identical final state after pause, missed batch detection, reconnect, seek inside a note, duplicate replay and old-epoch rejection. No held final voices | Seven native tracks. Synthetic reducer fixture separately verifies held pedal semantics. Piano SMF, live device alignment and R24 visual skew excluded |
| [Resources](PHASE_5_BENCHMARK.json) | 14 prints in 1/2/4 worker first and repeat trials, one PCM equivalence class. Peak measured reference worker working set 49,204 KiB. Slowest reference stem offline block p99 0.487 ms | Includes CPU, wall time, measured I/O and wall/audio ratio per job. First launch is process cold. OS cache was uncontrolled. No hardware cache-miss counter, streaming degradation trial, guaranteed disk throughput, device deadline or soak result |

### Attack and expression

The diagnostic cello attack did not cross −45 dBFS in 500 ms. Extending measurement found 627 ms. A quieter D sample and slow synth envelope warranted a second print. The D layer gained 1.85× and the opening cello dynamic rose to 100. Synth attack changed from 60 to 155 inverse seconds. Kept 300 ms for bowed starts and 10 ms for fast attacks. The final first 5 ms RMS windows, measured every millisecond on the left channel, crossed the threshold as follows.

| Piano | Violin | Cello | Bass | Marimba | Synth | Tabla | Veena |
|---|---|---|---|---|---|---|---|
| 8 ms | 86 ms | 258 ms | 4 ms | 4 ms | 4 ms | 0 ms | 0 ms |

Peak and RMS minima per scheduled note window exceed −40 and −60 dBFS respectively. Scan 100 ms windows after the first 200 ms of each expected sustained region. This check excludes release edges and does not establish that every articulation sounds natural. Native event log positions were compared against exact scheduled frame indices. The 0 and 137 sample latency impulses aligned exactly at frame 253 at both rates. A 1/7-beat regression distinguishes native scheduling from SMF projection. SMF tick error here measures notated endpoints, excluding synthesizer-specific dispatch and tempo rounding.

The stable synth A4 measured 440.000 Hz using interpolated positive crossings in a central 500 ms window. Five held bend anchors at 0, +50, −50, +100 and 0 cents were within 0.001 cent in this deterministic fixture. Velocities 48 and 96 differed by 6.02 dB RMS. Staccato crossed below the final amplitude threshold 24,000 samples earlier than tenuto. These checks apply to the calibrated oscillator. Neither vibrato recordings nor the Indian models have individual tuning or listening qualification.

### Recovery and limits

Tests cover stale hashes, approval binding, seven inventory states, missing assets, invalid articulations, stale transport epochs, grant denial with no export, non-finite audio, expired leases, simulated disk-full failure, in-flight cancellation with no successful event, worker faults, reopen and exact restore. No power-cut or physical disk exhaustion was induced. All numerical measurements are technical results. No human listening panel, player calibration, hidden duplicate scoring or professional approval occurred.
