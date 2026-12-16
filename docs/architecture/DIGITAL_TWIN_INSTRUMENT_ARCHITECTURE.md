# One instrument, two coordinated representations

Proposed D13. [Contract catalogue](../implementation/INSTRUMENT_CAPABILITY_CONTRACTS.md) defines shared state. The acoustic worker executes scheduled notes, expression, tuning, resonance, synthesis and rendering. The visual client maps acknowledged activity to a rig. The controller owns revisions and permissions. Neither the scene nor a model prompt can assert an audio action succeeded.

## Clock and transport

1. Preserve rational beat and tempo segments. Integrate absolute sample position once using the selected rate. Attach note ID, track ID, revision, epoch and event ordinal. Retain separate intended and applied frames to expose quantization.
2. The native device supplies a measured pair of monotonic time and presentation frame. For a predicted display time T, target frame = anchor frame + round((T − anchor time) × measured frames per second). Correct output latency exactly once if the anchor refers to submitted buffers. Log device, display and network delay estimates and recalibrate after driver changes.
3. Send acknowledged batches through a bounded nonblocking queue. A non-audio publisher adds correlation and causation IDs. Persist the immutable plan, checkpoints, exceptions and actual render receipt. Stream meters separately. Never write SQLite from a callback.
4. Sample visual state at the target frame. Map confirmed note-on to key travel, note-off to key release, CC64 to damper hold, pitch contours to string displacement when supported, and accepted parameter changes to knob motion. A held sound may outlive a released key. Label inferred fingering as approximate. [Three.js AnimationMixer.setTime](https://threejs.org/docs/pages/AnimationMixer) can sample clips. It does not supply device time.

| Transition | Required state handling |
|---|---|
| Play and live monitoring | synchronize epoch and snapshot before deltas. Late batches reconcile active state. Never delay sound waiting for drawing |
| Pause/resume | freeze presentation cursor, distinguish draining tails from stopped transport, reset anchors on resume. Restore voices by checkpoint plus preroll or approved frozen audio |
| Seek or device reset | increment epoch, flush obsolete events, release prior notes and pedals, restore nearest earlier checkpoint, replay to target including sustain and round-robin counters |
| Replay or reconnect | acquire snapshot and sequence watermark, deduplicate IDs, reject old epochs, backfill missing batches or resnapshot. On disconnect clear held poses |
| Offline faster-than-real-time | present measured job progress only. Save actual sample events for later playback synchronized to the rendered file |
| Interactive drag or key press | client sends a scoped command with base revision and request ID. Show pending status, then apply acknowledged result or roll back rejection. Human and agent actions share this route |

A user-selected instrument opens the same inspector as the future DAW. Geometry may use instanced keys, skeletal rigs, texture compression and lower detail when distant. Skip expensive shadows or avatars under pressure. Fall back to the accessible console if the GPU fails. The audio must remain identical with the client absent.

## Readiness gates

Prove identical reduced state after seek, pause/resume, dropped batches and retransmission over a 500-action recorded sequence. Zero stale epoch effects and no stuck keys after reconnect. Distinguish server commit latency R20 from future calibrated visible skew R24 (500 key/drum events, p95 ≤50 ms). Actual GPU, WebGPU/WebGL2 and rig testing belong to Phase 12. No Three.js deliverable or visual fidelity claim here.
