# Phase 5 readiness research | Audio Laboratory

16 December 2026. Decision scope is research and design. Preserve [Phase 1](PHASE_1_MASTER_RESEARCH.md), [Phase 4](PHASE_4_READINESS_RESEARCH.md) and D1–D12. The existing [3D study](../architecture/THREE_D_STUDIO.md) covers rooms and event mapping. No standalone functional twin report, measured device matrix, approved full ensemble, stateful native host, sound-bank inventory or rig licence inventory was found. The [twin proposal](../architecture/DIGITAL_TWIN_INSTRUMENT_ARCHITECTURE.md) fills the design gap only.

## Finding

A verified narrow path exists from the Phase 4 polyphonic piano fixture to an external instrument. The [Windows experiment](../validation/PHASE_5_PIANO.json) used one portable FluidSynth build and one CC0 upright. It produced repeatable stereo PCM. The [timing experiment](../validation/PHASE_5_PROBE.json) shows why the MIDI file alone cannot be the native scheduling clock. Preserve absolute score fractions through allocation. Pass native frame offsets where available and label the SMF route quantized. No case proves the sonic authenticity of an ensemble.

## Audio technology comparison

W/M/L mean Windows, macOS and Linux candidates. Except the piano experiment, platform entries indicate documented targets or proposed build investigations, never successful repository qualification. Resource notes are engineering expectations. No throughput benchmark is implied.

| Technology and primary evidence | Platform and setup | Interface and cost driver | Selection rationale |
|---|---|---|---|
| [miniaudio](https://miniaud.io/docs/manual/) | W/M/L, compile C source for chosen backends | callback, duplex and manual engine reads. Device buffers and conversions | First device spike. Small surface, retain own scheduler. No native plugin host supplied |
| [PortAudio](https://portaudio.com/docs/v19-doxydocs/writing_a_callback.html) | W/M/L native builds with host APIs | callback or blocking streams, host buffer negotiation | Compare if miniaudio fails device, loopback or latency gates. Requires separate DSP, files and plugin support |
| [RtAudio](https://github.com/thestk/rtaudio) | W/M/L C++ with selected native APIs | stream callbacks and device enumeration, conversion buffers | Compact alternate when a specific API behaves better. No full production graph |
| [JUCE](https://github.com/juce-framework/JUCE) | W/M/L C++ modules and format SDKs | audio devices, processor graph, format managers and editors. UI threads and dependencies | Strong host candidate. AGPL/commercial review before use. Higher coupling than isolated SDK adapters |
| Native C++20 blocks with [VST3](https://github.com/steinbergmedia/vst3sdk), [LV2](https://lv2plug.in/book/) and [AU](https://developer.apple.com/documentation/audiotoolbox/auaudiounit/isrenderingoffline) | platform toolchain, independent SDKs | explicit frame offsets, plugin state and buses. Highest implementation and maintenance effort | Long-term execution boundary. No device API required to run an offline graph |
| [FluidSynth rendering API](https://www.fluidsynth.org/api/group__audio__rendering.html) | W/M/L library or executable plus SF2 | pull sample buffers, MIDI channel operations or fast file render. Bank RAM and polyphony | Lowest-risk first instrument. Probe validates CLI only. Measure internal update granularity before promising single-frame response |

Keep Python control, SQLite and worker contracts. Do not run graph callbacks in Python. Compare device candidates on identical hardware, driver, rate, actual period, input/output channel count, negotiated format, dropped blocks, p99 callback, latency variance and recovery. Prefer the smallest candidate passing [R11](../implementation/AUDIO_QUALITY_VALIDATION.md) on each target. Document backend differences rather than forcing one driver everywhere.

## Instrument compatibility and software catalogue

See [licensing matrix](../licensing/PHASE_5_DEPENDENCIES.md) for distribution classes. Each selection needs an exact version/OS/architecture survey, including headless behavior, before enabling.

| Engine | Install and target | Automation and real capability | Resource and compatibility boundary |
|---|---|---|---|
| [FluidSynth](https://github.com/FluidSynth/fluidsynth) | W/M/L binary or library plus separately obtained [SoundFont](https://github.com/FluidSynth/fluidsynth/blob/master/doc/wiki/SoundFont.md) | SF2 bank/program, note, CC, tuning and pitch wheel. CLI file reference | Loaded samples and concurrent voices. No guarantee of mapped articulations. SF3 depends on build |
| [sfizz](https://github.com/sfztools/sfizz) | W/M/L C++ library or compatible plugin plus SFZ and samples | timed MIDI, region mapping, velocity ranges and [sequence selection](https://sfzformat.com/opcodes/seq_position/) | preload, stream buffers and storage. Test opcode subset, include paths, random selection and missing files |
| [Surge XT](https://github.com/surge-synthesizer/surge) | W/M/L standalone or compatible plugin | hybrid synth, MIDI, host automation and patch recall | CPU scales with unison, voices and FX. Pin original patch, disable random modulation for golden tests |
| [Vital](https://github.com/mtytel/vital) | W/M/L candidate, [Basic and paid editions](https://vital.audio/presskit/) or source build | wavetable synth, MIDI and exposed host parameters | unison, oversampling and GUI GPU. Verify source/binary parity, preset restrictions and offline activation |
| [Csound](https://csound.com/docs/manual/CommandFlags.html) | W/M/L CLI or API plus reviewed orchestra definition | score event scheduling, MIDI, control channels, offline files, modal and granular synthesis | opcode modules and control period matter. Treat instrument programs as executable |
| [SuperCollider](https://docs.supercollider.online/Guides/Non-Realtime-Synthesis.html) | W/M/L scsynth plus trusted SynthDefs | OSC bundles and non-real-time score files, modular synthesis | separate server, buffers, block rate and UGen availability. Keep language execution and network out of baseline |
| [STK](https://github.com/thestk/stk) | compile C++ on W/M/L, check rawwaves paths | physical models and sample-by-sample controls | per-voice CPU, stability at high feedback, calibration. Research reference for strings, winds and resonators |
| [Carla](https://github.com/falkTX/Carla) | W/M/L host and matching bridges | plugin rack, MIDI, OSC, routing and session recall | extra processes and audio routing. Compare manually. No assumption of headless bounce or security containment |
| [Ardour](https://manual.ardour.org/lua-scripting/) | W/M/L build or vendor binary | Lua session operations, tracks, automation and export workflow | session, disk and plugin overhead. Validate export path per build in Phase 9 |
| [REAPER](https://www.reaper.fm/sdk/reascript/reascripthelp.html) | licensed W/M/L install and trusted scripts | ReaScript, track state, render settings and stems | host installation and version-dependent APIs. Optional Phase 9 reference, never baseline |
| [Kontakt Player / full](https://www.native-instruments.com/products/kontakt-player) | W/M, vendor manager, entitlement and compatible libraries | MIDI, patch-specific host automation, recall. Full sampler adds editing | preload RAM, streaming disk and activation. Player library eligibility is per product. No Linux assumption |

## Acoustic method selection and research limits

Multisampling preserves actual attacks. Split by register, dynamic, articulation and release, crossfade overlapping velocity layers, log round-robin index per take and restore counters at checkpoints. A single stretched sample can shift formants and noise. Modal models fit resonant percussion using measured mode frequency, amplitude and decay per strike. Delay-line and excitation models can expose continuous bow, breath and pluck controls but require stability tests. Wavetables favor periodic electronic timbres. Band-limit interpolation and test aliasing. Grain engines retain evolving texture but require deterministic seed, window, density and source clearance. Hybrid candidates combine a sampled attack with a calibrated resonator or noise layer, phase-align and check tails independently.

[Research on the structure of mrdanga and tabla](https://musicacademymadras.in/catalogue/files/journals/Vol.36_1965.pdf#page=240) motivates mode-specific tests rather than a single drum transposition. [Siddiq’s nonlinear sitar model](https://gc.czasopisma.pan.pl/Content/101574/PDF/10_paper.pdf) motivates testing the bridge interaction separately from pitch bend. [Gamaka pitch-contour synthesis](https://ieeexplore.ieee.org/abstract/document/11137213) motivates explicit time-varying controls. These are design leads, not validation of these patches. See [family experiments](../architecture/INSTRUMENT_CAPABILITY_CATALOGUE.md).

## Hardware and installation estimates

Measured local Windows environment had 12 logical processors and 25,085,435,904 bytes physical RAM. The lab folder with portable files and archives occupied 24,719,256 bytes before temporary renders. These figures are not minimum requirements. No GPU, native CPU utilization, sustained streaming or driver benchmark was run.

| Planning tier | CPU and RAM estimate | Storage and graphics estimate |
|---|---|---|
| Offline basic | 4–6 modern cores, 16 GB, one worker | reserve 2 GB for tools and small fixtures plus output. No GPU required |
| Eight-part production | 8+ cores, 32 GB, benchmark 1/2/4 workers | 10–50 GB library allowance and 100 GB scratch on SSD. Integrated GPU for reduced viewport trial |
| Large orchestral | 12–24 cores, 64–128 GB | 0.5–2 TB library budget, separate SSD scratch. Trial 6–12 GB GPU for high-detail rooms in Phase 12 |

At 48 kHz stereo float32 one hour takes 1.3824 GB per stem before headers. Eight stems plus mix consume 12.4416 GB per hour. Reserve at least twice that for staging and more for retained revisions. 128 independent stereo sample reads at 48 kHz float32 imply 49.152 MB/s before layering and cache misses. Measure random-access p99 and starvation at cold and warm cache, not just sequential throughput. Bound preload by measured resident memory. Stop admitting workers before 75% system memory use, reserve device threads, unload inactive banks, stream ahead, freeze accepted parts and reduce visual quality before dropping audio. Test sample cache identity against bank and decoder hashes.
