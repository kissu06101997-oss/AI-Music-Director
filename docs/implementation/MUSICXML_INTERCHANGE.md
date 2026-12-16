# MusicXML 4.0 interchange

[notation.py](../../src/studio/notation.py) writes and reads uncompressed UTF-8 score-partwise 4.0. To check an export, inspect the returned report, import into a new candidate and compare its notation projection. The [reference schema](https://www.w3.org/2021/06/musicxml40/listings/musicxml.xsd/) covers much more than this subset.

## Supported subset

- Work number and title represent score ID and title. Part-list order, XML-safe part and note IDs, part names, measures, initial pickup and explicit voice text. Missing IDs get deterministic local defaults when valid. The importer expects unique IDs and consistent part maps.
- Pitched notes, integer alterations, rests, simultaneous equal-duration chords, tied pitches, multiple voices with forward and backup, and exact positive durations in divisions. Divisions are selected by least common multiple, limited to one million. Only 3:2 actual/normal time-modification is supported for tuplets. Duration remains authoritative.
- Initial fifths, G2/F4/C3 clefs and fixed chromatic transposition. Integer simple and compound meters may change at bar boundaries. Step BPM uses sound tempo with optional offset on the first part. Quarter metronome marks are also recognized. Output rounds BPM to six decimal places with warning when needed.
- Regular right barlines. Voice-associated dynamics pp, p, mp, mf, f and ff at note onsets. Staccato, tenuto, accent and marcato (strong-accent). Tie and tied elements are checked when both appear.

## Loss policy

The API returns preserved, normalised, intentionallyLossy, unsupported, warnings and errors. CompatibilityError carries a report on rejected input. CLI import and file export require --accept-loss after review. The importer normalizes measure numbers by order, chord labels, subdivisions, display type, timing and regular barlines. Missing information defaults to Study/Untitled, 4/4, 120 BPM, voice 1, G2, no transpose, velocity 80, A440 and the Western profile. The source work's movement, section, cues, locks, phrase labels, tradition and instrument bindings, tuning, cents, drone, tala, swara, bols, gestures, velocity and explicit CC curves remain in the revision. Unsupported technique names are reported by note ID.

The reader rejects unknown elements and attributes with diagnostics. This includes page layout, cross-staff marks, tablature, figured bass, nested tuplet markup, ornaments, drums, glyph selection and editorial typography. There is no opaque passthrough. Reject DTDs, comments, processing instructions, compressed MXL, inputs above 8 MB, mixed content and inconsistent voices or meters. The parser checks a bounded vocabulary, not every XSD rule. The external XSD check covers generated fixtures only. No notation editor round trip has been qualified.
