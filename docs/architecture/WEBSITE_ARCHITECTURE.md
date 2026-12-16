# Professional web DAW

Load a revision snapshot, resume the event stream and show engine connection, revision, transport, timecode, selection, unsaved preview and queue state persistently. Never report completion from elapsed time. A disconnected view is stale and read-only until reconciled.

| Workspace | Actions and source |
|---|---|
| Timeline and picture | proxy scrubbing, waveform tiles, cue overlays, trim, split, ripple preview, fades and automation lanes bound to source time |
| Music | piano roll, notation, velocity and controller lanes editing the same score and performance records |
| Mixer and rack | arm, solo, mute, buses, meters, sends, inserts and patch relink against capability data |
| Spatial | room and bed routing, object trajectories, monitor layout and explicit delivery profile |
| Production | team status and decision summaries, asset licences, provenance, event feed, render queue, comments, approval and version comparison |

During a fader drag preview locally, throttle monitoring commands and commit a single undoable diff on release. Handle concurrent edits with a base-revision conflict and side-by-side comparison. Undo creates a revision. Require keyboard equivalents, labelled controls, visible focus, non-colour status and reduced motion.

Use virtualized tracks and waveform pyramids. Web Audio/AudioWorklet may preview proxies after user consent. Device MIDI enters natively with optional browser permission. Show measured monitoring delay. No native plugin binary enters the browser.

[Acceptance tests](../planning/ACCEPTANCE_CRITERIA.md) · R21 · [Decisions](../decisions/README.md)
