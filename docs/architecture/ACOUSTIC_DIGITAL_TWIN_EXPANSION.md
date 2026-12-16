# Acoustic twin extension | design only

Preserve [Phase 5 state and transport](DIGITAL_TWIN_INSTRUMENT_ARCHITECTURE.md) and the [fidelity scale](../validation/PHASE_5_ACOUSTIC_FIDELITY.md). L1 is repeatable playable output. L2 adds demonstrated instrument-specific response. L3 requires matched independent reference validation. L4 requires qualified performer review. L5 adds synchronized interactive geometry. Score each binding and operating range separately. Unsupported combinations remain unclassified. The lab study confers no level.

## Acoustic method selection

| Method | Use when | Required discriminator |
|---|---|---|
| Multisampling | Timbre and attack identity dominate | Probe roots, boundary jumps, transposition, memory and mic coherence |
| Velocity layers and round robin | Force changes timbre or rapid repeats expose identical attacks | Distinguish measured timbre from gain scaling. Reopen restores sequence counters |
| Release and articulation samples | Pedal, mute, legato or hand stop changes release | Compare stop time, overlap, direction, speed and interval. Never synthesize a recorded transition claim |
| Modal bank | Bar, vessel or membrane modes are separable | Fit frequency, decay and excitation by contact. Hold out positions and force |
| Physical model or digital waveguide | String, bore, bridge or friction response depends on continuous input | Check loop stability, dispersion, tuning under pressure, onset and parameter limits with [waveguide theory](https://mail.dsprelated.com/freebooks/pasp/Digital_Waveguide_Models.html) |
| Spectral or procedural | Controlled texture, sub, riser or designed resonator | Measure aliasing, DC, peak, reset determinism and frequency trajectory |
| Hybrid | Cleared attacks plus responsive body and release | Test alignment, energy discontinuity, phase and tail against each component |

Hold out independently recorded takes by player and session. Predeclare matching, tuning and attack references, room and dynamic variation. Compare median and worst-zone onset, spectral envelopes, stable pitch, inharmonic peaks, release decay and continuous modulation. Review mismatches with blinded controls. A gain-only velocity difference cannot establish L3. No sample-accurate piano pose until native telemetry exists.

## Applied state to future geometry

Require dimensioned meshes, units in meters, measured pivots, local frames, region and control IDs, bounded curves, rest transforms and collision surfaces per specimen. Each mapping references exact asset and binding hashes. Observe the same approved patch state with or without a client.

| Family | Geometry and action binding |
|---|---|
| Regional percussion | Measure rim, shell, heads, lacing and mount. Map acknowledged tool and hand to surface coordinates, rebound and damping. Include continuous rub and held pressure only if observed |
| Orchestral percussion | Drum array centers and cymbal pivots, kettle pedal, bar layout and resonators. Use actual mallet assignments, choke and damper state |
| Brass | Bore exterior, bell and mouthpiece, valve travel, slide length, mute insertion. Map breath effort from validated performance state |
| Bowed and plucked strings | Nut, bridge, frets, bow plane and strings. Resolve supplied finger, stop, contact, direction and pull. Use low-cost vibration envelope from applied excitation, label inferred motion |
| Winds | Hole centers, pad linkage, keys and reed. Map confirmed fingering and air intervals. Never guess one unique fingering from pitch |
| Keys | Key pivots and stops, damper, hammer or tine, bellows, pedals and registers. Separate physical release from sustained voice state |
| Electronics | Panel parameter IDs, normalized knob arcs, switches, faders and pad pressure. Use acknowledged values and pickup mode to avoid jumps |
| Voice | Consented generic performer geometry, voiced intervals and supported vowel cues only. No identity reconstruction or invented mouth motion |
| Designed sound | Display actual envelope, rack state or waveform, with no invented physical instrument or agent |

Bind applied sample frame, ordinal, revision, session epoch, note, contact and instance to immutable playback batches. Preserve planned versus applied differences. Late batches restore from a checkpoint. Seek releases old holds, increments epoch and replays counters including damping. Clients resubscribe at a watermark. Offline renders replay on the file timeline. Unknown feedback means absent or explicitly estimated visuals. UI gestures submit the same scoped command path and roll back on denial.

## Lightweight presentation budget for Phase 12

Use glTF 2.0 with a separate versioned semantic map. Compare [GLTFLoader](https://threejs.org/docs/pages/GLTFLoader.html) with Meshopt and Draco alternatives, KTX2 texture transcode, fallback assets and decompression budgets. Reject scripts, external URLs, oversized buffer views, unknown joints and malformed image dimensions. Lazy load room and focused instrument, then nearby detail. Share geometry and materials for repeated keys and seats. Use [R3F instancing, demand rendering and LOD](https://r3f.docs.pmnd.rs/advanced/scaling-performance). Stream bounded chunks off the audio thread, cache by hash, release textures and animation buffers when leaving a room. Disable shadows and high-cost rigs before dropping interaction. Stop drawing when hidden and seek on return.

Proposed experiments use 1, 8 and 32 visible seats on integrated and discrete GPUs. Measure cold startup, peak CPU/GPU memory, frame p95, event backlog, repeated mount disposal and fallback to headless. Preserve R20 replay, R24 500 events with calibrated p95 ≤50 ms, no stuck controls and R33 live-load gates independently. Compare offline PCM with and without the client. No browser, rig or live synchronization was implemented or tested.
