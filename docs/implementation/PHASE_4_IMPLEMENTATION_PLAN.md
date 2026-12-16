# Phase 4 implementation checklist

Baseline df0bd6ecd7bd5c4bb49177f673fb2f3a6ef5d1b4 matched main and origin/main. Reviewed the listed project documents and the complete readiness report. The owner authorized the copy-ready section and Phase 4 only. Preserve D1, D3, D6, D9 and D11. Retain the original 1.0 score contract for existing revisions.

- [x] R03/05/32 versioned symbolic score, invariants, migration, exact step clocks, meter and pickup
- [x] R03/06/07 instrument and tradition profiles with bounded vocabulary and provenance
- [x] R03/29 MusicXML 4.0 subset, hostile input checks and compatibility reports
- [x] R03/07 MIDI Type 1 projection, independent decoding, channel lifetime and cleanup
- [x] R07/35 100 adversarial cases twice, exhaustion, dry bindings without score changes
- [x] R20/25/26/29 real operations, scoped edits, restore, local CLI and explicit loss review
- [x] R03/07/30/31/32/34 20 round trips, machine evidence, six CI cells, licence and documentation checks

Use standard-library XML and binary primitives and existing jsonschema. Validate exported examples separately against W3C XSD where available. Keep audio, plug-ins and performer quality outside this gate.
