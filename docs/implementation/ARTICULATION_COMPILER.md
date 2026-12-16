# Performance compiler and patch binding

compile_score validates a score then builds semantic technique start/stop records, per-part channel events, assignment intervals and cleanup instructions. Velocity is explicit. Staccato, tenuto, accent, marcato, legato and tremolo remain directions for later realization. There is no inferred gate shortening or manufacturer keyswitch. Use explicit cc1, cc11, cc64 and bend points for modulation, expression, pedal and pitch. Relative times are fractions from onset. Continuous gestures are ordered samples with no implicit interpolation. Tied continuations cannot add independent pitch or controllers.

## Channel invariants

Reserve zero-based channel 9. First reuse the lowest available channel belonging to this part, otherwise take a new channel. Never share across tracks, even when disjoint, to avoid dependence on cross-track ordering. Fifteen channels is an aggregate pool. Exhaustion aborts without stealing. Subtick notes that would collapse are rejected.

Set ±2-semitone sensitivity with RPN 0, deselect RPN, initialize bend and CC values, then apply onset points before note-on. Express cents as a nearest 14-bit offset plus the requested signed bend. Reject overflow. Emit endpoints before note-off. Sustain ≥64 extends ownership until explicit pedal lift. Reset modulation, expression, pedal and bend before reuse. Stable ordering completes the previous release and resets before an equal-time retrigger. Missing pedal-up fails. Channel pressure is unsupported.

Compilation is pure and publishes nothing on cancellation or failure. No live notes exist to release. The plan provides emergency cleanup per used channel including pedal-off, all notes off, all sound off, bend center and controller baselines. A future streaming worker must send those messages on interruption. This phase never contacts hardware.

## Binding proof

The patch mock contains ID, semantic instrument and action map. Resolve technique, bol and gesture labels against it. Missing actions appear in the report. The basic CLI mock supports normal. Extended also supports accent and legato. Bindings stay outside the score and never convey licence rights. R03 compares two bindings against the same cello revision. No plugins are scanned or loaded.
