# Score IR 1.0

The source of truth is a canonical sorted JSON object with schema scoreIR/1.0. [music.json](../../src/studio/music.json) defines score and profile under $defs. [score.py](../../src/studio/score.py) adds cross-field checks. The older score/1.0 remains readable and stored unchanged. Use the score service for writes to the reserved music key. A snapshot addresses immutable JSON by SHA-256. No SMF or XML sidecar is needed to restore the canonical score.

## Structure and validation

- Each score has one named movement and section, stable IDs, cue references, key fifths, tuning reference, tonic MIDI number (sa), drone MIDI number, tala, tempo, meter, pickup, bar count, locks and ordered parts. IDs for work, movement, section, measures, parts and notes must be distinct. Voices and phrase and chord labels group notes locally.
- A part has name, semantic instrument ID, profile, clef, chromatic transpose and note/rest records. Written step, integer alter −2 to 2 and octave determine MIDI number. Add the part transpose in semitones to obtain sounding 0–127. Cents offset is separate. Rest pitch fields are both null. Unsupported vocabulary or invalid pitch, voice, measure or duration fails validation.
- Notes are entirely within one generated measure M1…Mn. Split sustained pitches with start, continue and stop ties in the same voice. Simultaneous events in one voice need the same nonempty chord label, start and length. Independent voices can overlap. Swara, bol, gesture, triplet flag, dynamic, articulation, velocity and controller points carry intent. See [profiles](TRADITION_PROFILES.md).
- Locks cover an inclusive part/bar interval. A scoped edit checks expected head and lock intersections, changes technique and optionally velocity, validates the result and commits revision and events together. Broad replacement refuses locked scores. History restoration remains an explicit authorized project operation. An edit writes a new whole-score blob. Unrelated part values are compared canonically rather than re-composed.

## Migration and boundaries

For score/1.0, migrate copies tempo, meter and supported part and note fields, spells MIDI numbers with sharps, defaults to a single voice per part and infers bars from note endpoints. It rejects unsupported legacy techniques, ambiguous overlaps, unsplit bar crossings and incompatible IDs rather than inventing musical intent. For example the Phase 3 demo's placeholder technique “test” is outside the new vocabulary. Existing projects can still be inspected using the Phase 3 revision CLI. No automatic database rewrite. Unknown fields or versions fail. Future migrations must operate on copies.

See [fixture construction](../../tests/corpus.py) and [compatibility evidence](../validation/R03.json). These are symbolic examples. Cue references are identifiers and are not checked against an external film edit list.
