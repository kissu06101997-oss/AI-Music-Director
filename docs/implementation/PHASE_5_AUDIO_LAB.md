# Audio Laboratory 0.5.0

The operator supplies a trusted checkout, compiler, working directory and local project root. No DAW, model key, cloud storage, visual client or network service is required to run the renderer. The [decision](../decisions/README.md) preserves the symbolic score and keeps adaptive direction and visualization outside this phase.

## First print

Use Python 3.12 or 3.14 and C++20 with MSVC x64 Build Tools on Windows, Apple Clang on macOS or GCC on Linux. The Windows build uses vswhere and vcvars64. Run from the repository root. The supplied power shell example uses a fresh project and a unique name.

~~~powershell
uv sync --locked
uv run studio audio doctor
uv run studio audio build
$name = "FirstPrint"
$base = (uv run studio project create $name | ConvertFrom-Json).head
$source = uv run studio score create $name --base $base | ConvertFrom-Json
uv run studio audio inventory $name
~~~

The score example creates a Cello part. To print without a bank, import a Synth-only Score IR into a new project using the [symbolic CLI](CLI_REFERENCE.md). The tests include [one such score](../../tests/test_audio_engine.py). For a self-contained demo run the following after building.

~~~powershell
$name = "SynthPrint"
$base = (uv run studio project create $name | ConvertFrom-Json).head
uv run python -c "from pathlib import Path; from tests.test_audio_engine import synth; from studio.contracts import encode; Path('sessions/SynthPrint/inbox/input.json').write_text(encode(synth()))"
$score = uv run studio score import-json $name input.json --base $base | ConvertFrom-Json
uv run studio audio bind $name --base $score
$print = uv run studio audio render $name --base $score | ConvertFrom-Json
uv run studio audio export $name --base $print
uv run studio audio qc $name
uv run studio audio provenance $name
~~~

Use the exact part instrument names from the [catalogue](../architecture/PHASE_5_ACOUSTICS.md). A different ID can identify each instance. Bind returns the reviewed mapping, render persists the binding with the receipt. Specify `--rate 44100` or `--rate 48000` and optionally `--bright Synth` with the matching Synth or Veena part ID. Rebinding leaves the music artifact unchanged. An alternative proposed through the service must resolve the human approval for the exact base, score, part, old and new mapping, backend and rights. A digest alone cannot issue approval.

## Exact assets and reproducibility

1. Follow the [pinned Windows piano instructions](../validation/PHASE_5_READINESS_REPORT.md). Put only the reviewed originals under `.local/lab5`. The worker copies its allowlisted files into private staging and rechecks hashes. It has no general SF2 or script command.
2. The [zone lock](../../src/studio/bank.json) gives case-sensitive paths under [VSCO 2 CE](https://github.com/sgossner/VSCO-2-CE/tree/440300901dfe9275fd84e0b7763af1f8443ae62e). Copy each of those eleven original WAVs by basename into `.local/lab5/chamber`. Relink by placing the exact hash at that locator. No automatic download, recursive search, SFZ parser or automatic activation. See [rights and build notes](../licensing/PHASE_5_PRODUCTION_REVIEW.md).
3. A first authorized owner print probes the exact tuple. An inventory can report Unverified until successful. Missing, Restricted, Quarantined, Incompatible and Unsupported each require a separate remedy. Changed hashes cannot be approved by renaming. Only the operator may rebuild the trusted executable and its manifest. Keep the build tree outside imported projects.
4. Run `uv run python -m tests.recall_lab`, then `uv run python -m tests.reference_lab NewCourtyard` in a fresh directory name. Use `uv run python -m tests.audio_lab renders/NewCourtyard` with FFmpeg and FFprobe installed. These dedicated labs generate reports in docs/validation. Use a separate checkout for experiments to preserve reviewed measurements. Fixed DSP and PCM can repeat within an exact build. Job IDs, file dates, scheduler times and BWF references will vary.
5. To print interactively use `studio audio reference NAME --base REVISION` on an empty project instead of importing a score. Render using the returned revision. `studio score revise NAME Cello 17 24 accent --base PRINT` branches from the first print. Re-render, export and use `studio revision restore NAME PRINT --base REVISED_PRINT`. The original files remain in the immutable blob store.

## Job semantics

The service uses WRITE_AUDIO and CONTROL_PLUGINS and rechecks the head, grants, quarantine and lease before publication. Each print has a UUID. SQLite stores job state and progress after each track. `studio audio jobs NAME` and `studio audio cancel NAME JOB` work from a second console. The worker watchdog kills on cancellation or deadline. `studio audio recover NAME` marks expired jobs abandoned. A fresh render starts a new job. Review a failed binary before explicit `studio audio retest NAME HASH`. Export requires EXPORT_FILES and publishes a new directory after verifying hashes. Errors use exit 2 for invalid input, 3 for denied authority and 4 for runtime or storage errors.

A four-second common drain follows the score. Reject invalid samples, clipping, silent prints, unresolved final two-second tails and inconsistent file sizes. A 600-second score and 32-part limit bound normal jobs. Native instrument voices and control curves remain per note. Every printed native action comes from worker feedback. MIDI piano control endpoints are projected, without an inferred sample acknowledgement. The dry graph accumulates in double precision, writes IEEE float32 stereo BWF and reuses only the exact retained stem plus plan context. The offline merge consumes latency-prefixed source buffers at their corrected origins. The graph utility calculates cumulative path delays. Current instruments expose no nonzero algorithmic delay. Arbitrary inserts, shared returns, sidechain routing, surround, RF64, streaming samplers, configurable keyswitch preroll and resampling devices remain outside the qualified graph.

Hard termination can leave unreferenced blobs or staging data. A failed job cannot publish a new head. Retain those files until an operator has verified references and backed up the project. Recovery does not blindly delete user data.

## Separate host and device labs

The [host workflow](../../.github/workflows/foundation.yml) checks out one MIT header revision under `.local/sdk/pluginterfaces`. Run `uv run python -m tests.host_lab`. Only a locally compiled fixed test module and a named Apple system unit are admitted. A process per operation supplies crash isolation. A process by itself provides no filesystem or network sandbox. General untrusted plugin scanning, module paths, UI, opaque state and embedded media are disabled. Review [R09 evidence](../validation/R09.json) before any expansion.

Place the reviewed miniaudio header from the [licensing review](../licensing/PHASE_5_PRODUCTION_REVIEW.md) at `.local/sdk/miniaudio.h`. Use `studio audio build-device`, then `studio audio devices` to enumerate. No capture occurs during enumeration. The dedicated lab operator must explicitly select a calibrated digital pair. With a known return and no speaker feedback route, `studio audio capture NAME --arm loopback "OUTPUT" "INPUT"` records 600 seconds. The separate monitor mode passes input through at 0.2 gain and records it. Both require an authorized human. Do not substitute a microphone for digital loopback. Use the device log, timing CSV, raw take, driver telemetry and failure record together. The callback uses fixed storage, an atomic ring and a monotonic clock. Disk work runs off the callback. A full ring invalidates the take. Driver-level losses, clock accuracy and callback latency need physical verification.

The initial capture reader measures one marker per second, calibration, residual and drift. Require zero drops and at most one sample residual, including independent driver confirmation. Recalibrate after device changes. No release device backend has been chosen.
