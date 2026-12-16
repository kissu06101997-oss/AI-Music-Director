# Picture, spotting and conform

Import authorised screenplay, movie or clip as a fingerprinted source. Record reel ID, native presentation timestamps, frame-rate rational, start timecode, drop-frame display convention, audio origin and proxy-to-source map. For variable frame rate retain individual presentation times. Reject missing or discontinuous timing until resolved. Never infer time from browser frames.

For constant rate N/D, map frame i to round((originSeconds + i × D/N) × sampleRate) using rational arithmetic and nearest-even ties. At 30000/1001 and 48 kHz, frame 100 lands at sample 160160 for zero origin. Keep a separate musical beat map. Mark anchors as picture-locked or beat-locked and surface impossible constraints.

## Spotting contract

Segment film → act/reel → sequence → scene → cue → beat. Cut detection offers candidates. Combine authorised transcript intervals, motion, silence, dialogue, gestures, on/off-screen and diegetic tags with confidence and human edits. Each cue has stable ID, source in/out, hit offsets, theme reference, emotional arc, dialogue exclusions, transition and review status. The director may select deliberate silence. No automatic emotional accuracy assumption.

When picture changes, align unchanged source intervals, split intersecting cues, mark deleted hits orphaned and ask for unresolved matches. Recompute affected tempo and post tracks. Preserve unaffected stems. Persist a theme ledger, per-reel summaries and checkpoints. Resume from approved summaries plus relevant clips. Report onset/end errors, masked dialogue time, continuity and revision differences per cue.

[Acceptance tests](../planning/ACCEPTANCE_CRITERIA.md) · R05 · [Decisions](../decisions/README.md)
