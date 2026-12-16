# Native execution and DAW interchange

The control service compiles an acyclic graph of timestamped MIDI, automation and audio buffers. Validate ports, layouts and rate conversion at graph build. Instrument or input → inserts → track → group and sends → stems → mix → delivery. Sidechains are dependencies. Reject implicit cycles. Run floating-point processing with explicit file conversion. Default film fixture is 48 kHz, float stems and 24-bit delivery. Dither once at final integer reduction.

## Capture and monitoring

Arm a named input with device consent. Measure loopback delay, record device time and sample offset, preserve the unprocessed take, punch boundaries and non-destructive comp list. Write from a bounded ring on a disk worker. On overflow mark the gap and invalidate the take. Never hide discontinuities. Preallocate callback memory. Keep locks, model calls, filesystem access and IPC waits off the callback. Swap prepared graphs at block boundaries. Send metering through a lossy queue.

## Render and recovery

For each merge delay faster paths by maximum accumulated latency minus own latency, including oversampling and resampling. Rebuild when latency changes. Record block size, seed, state, build, clock, preroll and tail. Drain until declared release or threshold below −90 dBFS for two seconds after release. Flag a 30-second cap for review. Require real-time print for unsafe offline plugins. Freeze approved nondeterministic takes. Match deterministic PCM only within locked configurations.

Start with external FluidSynth plus separately cleared SF2. Add sfizz/SFZ and Surge XT via proven hosts. Prioritize VST3, LV2 on Linux and AU on macOS. Each scanner and render worker has separate lifetime, watchdog and quarantine. On missed deadline mute the failing node, mark discontinuity and stop publication.

## Interchange ladder

Evaluate Carla as a reference rack, Ardour Lua for open sessions and REAPER ReaScript for licensed sessions. Carry track IDs, positions, tempo, automation, assets, plugin state references and a mapping report. Work on copies, read back and compare. For incompatible routing deliver consolidated stems, MIDI, tempo and printed returns. Native C++ hosting grows behind this same contract. Additional DAWs require separate qualification.

[Acceptance tests](../planning/ACCEPTANCE_CRITERIA.md) · R08, R09, R10, R11, R33 · [Decisions](../decisions/README.md)

## Phase 5 readiness refinement

The [timing probe](../validation/PHASE_5_PROBE.json) shows an SMF-only route can move a rational onset by four samples at 48 kHz. Keep the Phase 4 file projection and add a separate absolute-frame execution plan under D13. Use the [render specification](../implementation/AUDIO_RENDERING_SPECIFICATION.md) for graph latency, tail and file decisions and [host specification](../implementation/PLUGIN_HOSTING_SPECIFICATION.md) for scanner and worker isolation. The portable FluidSynth experiment is external evidence only. No runtime backend is enabled.
