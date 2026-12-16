# Phase 5 Audio Laboratory | proposed implementation order

Research is complete for a design review only. No execution authority follows from this document. R08, R09 and R11 remain mandatory. [Owner handoff](PHASE_5_PRODUCTION_PROMPT.md).

| Milestone | Dependencies | Implementation and review evidence |
|---|---|---|
| 5A Contracts | explicit owner approval and baseline check | Reconcile D13 with D1–12, implement strict capability, performance, state, rig and receipt contracts with migrations, rights, fixture manifests and CLI diagnostics. Preserve R03/07 hashes |
| 5B Discovery | 5A | Safe inventory, seven result states, fingerprinting, grants, signed or reviewed dependencies, asset closure, sandbox availability and denial tests. Obtain authorized lab matrix |
| 5C First audio | 5B and cleared SF2 | Isolated FluidSynth worker, staging and independent WAV inspection. Compare absolute timing with SMF. R08 piano load, controls, state, recovery and repeat prints. Reject missing patch |
| 5D Native graph | 5C | C++20 fixed-block offline plan, exact frame timing, state restore, automation, latency compensation, tails, WAV/BWF and independent stems. Compare sfizz and synth path. Prove cancellation and disk failure |
| 5E Hosts | 5B + 5D | Scanner and worker fault tests with original safe fixtures, VST3 on W/M/L, LV2 Linux, AU macOS. Run R09 and R08 by enabled backend. CLAP is optional research |
| 5F Devices | 5D and lab access | Compare device APIs on matched machines. Native monitoring and capture, ten-minute R11 digital loopback, recalibration, underrun recovery and measured resource budget |
| 5G Ensemble | 5D + required qualified instruments and rights | Run the workflow below. Keep unfilled slots explicit. Verify hashes and playback checkpoints. Run headless twin replay with recorded applied events |
| 5H Qualification | 5A–G | Publish [all gate results](AUDIO_QUALITY_VALIDATION.md), versioned manifests, dependency notices, listening notes, six regression cells, reproducible commands and limitations. Stop for review |

## Reference project specification

Create an original 32-bar score in 4/4 at 96 BPM, 80 seconds before tails. Store score and SHA-256 first, then reload the saved revision. At 48 kHz bar 17 begins at frame 1920000 and bar 25 at 2880000. Label bar 1 calibration attacks and include matched notes at velocities 48 and 96, pedal, releases, short and sustained attacks, a quiet interval, expressive curves and deliberate end silence. Use non-overlapping calibration windows for isolated listening. Preserve R07 channel safety by rendering parts independently when required, with identical beat and transport origins. Do not fold channels together.

| Part | Candidate path and proof | Current status |
|---|---|---|
| Piano | FreePats Upright KW small SF2 in FluidSynth. Pedal and layer verification | Phase 4 fixture audible data generated, new ensemble untested |
| Violin | verify exact VSCO CE SFZ or approved original multisamples, legato transition and bow | candidate only |
| Cello | cleared SFZ with documented sustained and accent actions | accent availability unverified |
| Bass | identify acoustic double bass and range in cleared library, validate attack | candidate only |
| Percussion | cleared orchestral percussion zones, mallet and decay | candidate only |
| Synthesizer | original Surge XT patch, pin oscillator behavior and filter automation | unverified |
| Tabla | authorized recorded dayan and bayan stroke map with tala and pressure test | missing verified bank |
| Veena | authorized pluck and slide set or validated physical instrument, gamaka trajectory | missing verified bank |

1. Load immutable score, capture worker environment, check rights and compile performance with preserved rational anchors. Discover and bind actual patches. Reject required gaps. An incomplete diagnostic run may print qualified parts only with a missing-part report.
2. Render dry stems plus recorded common tail, validate channels, silence, control endpoints, tuning and aligned starts. Produce a fixed linear sum with documented safe gain and no master effects. Record PCM and file hashes separately.
3. Branch from accepted baseline. Change only cello articulation in bars 17–24 from normal to accent. Require a real mapping and measured change. Reprint cello through dependent tails, re-sum and re-run affected QC. Assert seven untouched stem hashes, seven part hashes and all out-of-scope score events unchanged. Rebind a different approved patch as a separate experiment without altering the score.
4. Restore the original revision and its exact retained files. Check the new restore head links to original content. Save score, plan, dependency, rights and approval digests, worker version, state, time map, per-stem reports, event sequence, failures, resource logs and listening review. No paid provider required.

Keep the control plane available through existing CLI and future MCP/HTTP adapters. Downstream film, Foley, dialogue, SFX, song and game cues can supply other source types under the same sample clock. Preserve bus taps, multichannel layouts, object IDs and time references for later mixing, mastering and ADM/BWF. A licensed Atmos handoff remains independent. Digital twin delivery here means contracts and replay only. DAW adapters, autonomous direction, web DAW, character animation and physical performer QA belong to their roadmap phases.
