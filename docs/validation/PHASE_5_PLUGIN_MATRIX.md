# R09 instrument and recording evidence

## Instrument compatibility

[Exact records by job](R09_INSTRUMENTS.json) from [d25bd5f](https://github.com/kissu06101997-oss/AI-Music-Director/actions/runs/49763658116) include worker, module, preset and PCM digests. Each PASS covers four offline configurations using fresh instances at 44100 and 48000 Hz with both 128 and 256 frames. Live renegotiation, hot swapping and arbitrary installed plugins remain untested. A dash denotes outside the tested matrix.

| Instrument | Format and identifier | Windows Server 2025 AMD64 | Linux x86-64 | macOS 26.7.3 arm64 | Recall path |
|---|---|---|---|---|---|
| Courtyard Keys 0.5 | VST3 2046504473616c6331356b43644d6941 | PASS | PASS | PASS | Component stream |
| Courtyard Keys 0.5 | CLAP studio.courtyard.keys | PASS | PASS | PASS | Plugin state stream |
| Courtyard Keys 0.5 | LV2 urn:studio:courtyard:keys | — | PASS | — | Host saves brightness port |
| Apple DLS | AU aumu/dls /appl 67072 | — | — | PASS | Host saves program 0 and CC7 gain 88 |

Discovery is a query of the specified module or system component. Courtyard Keys is original polyphonic DSP loaded through real format adapters. The Apple synth is an independent installed instrument. Neither an arbitrary folder scan nor an editor was enabled. The host uses a fixed preset snapshot. LV2 and AU recall covers the listed settings only. No factory bank browser, arbitrary opaque LV2 or AU state, AUv3 or third-party library inference.

For every tuple the worker instantiated the instrument, printed the selected mono channel offline and reloaded saved state in a new worker. The restored audio was byte-identical. Compared with the full performance, independently dropping E5, bend, expression CC11 or the brightness step (CC7 on Apple) produced four distinct alternative hashes. MIDI events were aligned to blocks. The 150–230 ms Hann-windowed projections at A4 and E5 both exceeded 0.00001 amplitude. E5 exceeded its single-note control by at least 486×. This tests overlap directly. It does not certify independent per-channel bend routing inside plugins. The separate [effect matrix](R09.json) tests additional audio processors.

Release was audible in the signal after note-off in all cases. Keys reached exact zero for the last 100 ms of two seconds. The initial Apple two-second window left a peak of 0.00060–0.00107. With the extended eight-second print, final two-second peak was at most 5.62e−7, below the 0.0001 quiet threshold. Retain the measured residual. No exact digital silence claim for DLS.

In each case after load and before rendering, force worker exit 77 and separately stall for 25 seconds under a 1.5-second watchdog. Both produced no processed file. Reopen the disposable project, confirm persistent host-digest quarantine, deny retry, explicitly clear the trusted test fixture, then recover and validate unchanged head. Zero controller exits across 32 crash and 32 timeout injections. No random plugin-internal fault was induced. The host-digest quarantine can block unrelated fixtures sharing that worker. No operating-system security boundary was established.

Repeat in a trusted checkout with the exact clean DPF and Steinberg header revisions specified in [the lab](../../tests/instrument_lab.py) under .local/sdk. Run `uv run --locked python -m tests.instrument_lab` with Python 3.14 and a native compiler. The hosted workflow runs this only on 3.14. Do not load unknown code.

### Native containment investigation

Before admitting external modules, stage only authorized content and use a broker with explicit read/write capabilities and no ambient project authority. For Windows test [AppContainer](https://learn.microsoft.com/en-us/windows/win32/secauthz/appcontainer-isolation) without network capabilities plus job limits for descendants and resource use. For macOS evaluate a separately signed XPC worker with [App Sandbox](https://developer.apple.com/documentation/xcode/configuring-the-macos-app-sandbox), restricted entitlements and brokered files. For Linux combine [Landlock](https://docs.kernel.org/userspace-api/landlock.html) with mount, process and network namespaces and seccomp. Detect unavailable features and fail closed. Require denial tests for unrelated files, network, process launch and inherited handles, plus resource exhaustion and legitimate state recovery. These options are unqualified on all platforms.

## R11 route decisions

[Recorded evidence](R11_DIGITAL.json) supplements the [original inventory](R11.json). The [acceptance text](../planning/ACCEPTANCE_CRITERIA.md) sets numerical digital requirements and separately keeps the physical pair open. A software path can measure the numerical portion. Only a verified physical interface path can close the additional hardware requirement.

| Path | Digital timing test | Physical gate |
|---|---|---|
| [WASAPI process loopback](https://learn.microsoft.com/en-us/samples/microsoft/windows-classic-samples/applicationloopbackaudio-sample/) | PASS for this process tree. Shared console render, application-only return. No microphone or unrelated applications recorded | BLOCKED, no physical return |
| Windows endpoint mix, native buses, paired virtual devices | Eligible for numerical test if isolated, live and measured. Whole-system mix excluded for privacy. An offline file copy cannot qualify | No |
| [PipeWire](https://docs.pipewire.org/page_module_loopback.html) or [JACK](https://man.archlinux.org/man/jack_iodelay.1.en) graph, macOS [BlackHole](https://github.com/ExistentialAudio/BlackHole) | Potential isolated digital routes. Log graph quantum, conversion, clocks and xruns. No Linux or macOS capture performed | Virtual routing alone cannot verify a physical pair |
| Interface internal hardware return | Can test a real driver and device clock if documented and measured. Verify the tap location | Internal taps bypassing physical ports leave the external pair untested |
| S/PDIF or ADAT out to matching digital input | Eligible with one synchronized clock, calibrated return and all required measurements | Qualifying candidate. No such pair available here |
| Analog cable or room microphone | Can measure analog latency separately | Does not establish the digital criterion |

Minimum remaining setup is access to a full-duplex stereo interface with matching 48 kHz digital output and input, compatible cable, clock lock, identified driver, period and loss counters. Borrowing a verified setup is sufficient. No purchases, driver installations or subscriptions occurred. Confirm routing and recording permission before arming. Run the [device protocol](../implementation/PHASE_5_AUDIO_LAB.md), retain raw audio privately and record driver version, clock, loss counts, p99 callbacks, residual and recovery. No device-specific latency can be inferred from the software path.

### Windows software capture

The [native probe](../../src/studio/process_loop.cpp) sends independent interleaved deterministic signs at ±2⁻¹⁷. The 9600-frame shared buffer and 10 ms period are separate from plugin blocks. Captured 602 seconds including one second on each side, 60,200 packets of 480 frames. A 256-frame pre-roll correlation measured 4246 frames (88.46 ms) including stream startup. After alignment, all 28,800,000 measured stereo frames matched in sign on both channels, zero residual frames and zero measured drift. This is a continuity and channel test. Amplitude identity was not required. Peak 0.00001240, zero nonfinite or full-scale samples, silent or discontinuity flags, missing packets, timestamp errors and empty render buffers. QPC advances exactly 100000 units of 100 ns per packet, giving 48000 Hz. Returned device position stayed zero. Physical clock accuracy and driver underruns or overruns remain unknown. Forced termination of a short test left no take and a fresh five-second capture succeeded.

Build using `uv run --locked python -c "from studio.build_audio import compile_native; compile_native('.local/audio','process_loop',['ole32.lib','mmdevapi.lib'])"`. In a new empty private directory run the built process_loop.exe with argument 600, save stdout to measured.txt and keep packets.csv and capture.f32 together. From the repository invoke [verify](../../tests/digital_lab.py) with that directory as a Path. Verification includes an interrupted and restarted short capture. Existing evidence is in renders/Qualification/Digital. Never rerun in the existing capture folder.
