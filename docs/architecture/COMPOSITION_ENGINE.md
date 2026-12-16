# Composition and notation

Represent a work as movements, cue references, reusable motif IDs, sections, parts and voices. Each note has stable ID, rational quarter-note onset and length, spelled pitch, octave, cents relative to tuning, velocity intent, ties, articulation and phrase. Distinguish written and sounding transposition. Store meter grouping, tonic, tuning, tempo segments, harmony, rests, locks and dramatic anchors alongside the score.

## From brief to score

Extract permitted abstract descriptors such as tempo range, texture, harmonic density and orchestral balance. Discard imitation directives. Propose distinct motifs, assign dramatic functions, transform intervals and rhythms through scenes, then voice against range, breath and density limits. Respect tradition-specific phrase rules and cycles where functional harmony does not apply. Flag accidental crossings, unresolved transitions, masking and repetition for musical review.

Normalize consecutive intervals and duration ratios for reference comparison. Flag matching eight-note windows even after transposition, retain source offsets and require review. Also audition shorter distinctive phrases and recording similarities. A clean comparison covers only supplied references and gives no legal assurance or claim of authorship by another composer.

## Projection rules

Integrate tempo in quarter-note space. For constant BPM use seconds = quarters × 60 / BPM. Specify ramps with an explicit time law and bound the approximation error before MIDI export. Quantize absolute endpoints once at 960 ticks per quarter for the initial MIDI subset. MusicXML carries spelling, voices, ties and durations. MIDI carries performance and tempo. Preserve unrepresentable ornament, automation and intent in the project with an export loss report. Reimport to a branch. Require approval for any lossy substitution. Reserve MIDI 2.0/UMP for negotiated devices.

[Acceptance tests](../planning/ACCEPTANCE_CRITERIA.md) · R03, R04 · [Decisions](../decisions/README.md)
