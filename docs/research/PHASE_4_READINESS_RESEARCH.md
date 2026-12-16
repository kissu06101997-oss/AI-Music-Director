# Phase 4 Readiness Review and Codex Implementation Brief

## Readiness assessment

The repository is ready to enter its **actual approved Phase 4: Musical core**, not the earlier provisional “Music Director intelligence” phase. The repository’s dependency-ordered roadmap explicitly defines Phase 4 as **tempo and meter maps, notation, MIDI, tradition profiles and articulation compilation**, with exit evidence tied to requirements R03 and R07 plus a score-preserving patch dry run. Phase 5 is separately defined as the Audio Laboratory, so plugin hosting, actual instrument scanning and rendered stems should remain out of scope for Phase 4. citeturn515894view1

The current project status independently confirms that Phase 3 is implemented and Phase 4 is not started; it also names the next development action as defining supported musical round-trip fixtures for R03/R07. citeturn549094view3 The long-term architectural intent remains consistent with the original research: Score IR is the authoritative internal representation, MIDI and MusicXML are interchange/execution formats, the system remains local-first and editable, Indian instruments and traditions are first-class rather than treated as generic “ethnic” patches, and future rendering, spatial, Atmos, web and 3D layers should consume the same structured production state. fileciteturn0file0

My Phase 4 recommendation is therefore **GO**, with one important boundary: Phase 4 should establish a robust symbolic music kernel and deterministic performance compiler, but it should **not** pretend to solve professional expressive performance, plugin hosting, audio rendering or Music Director intelligence yet. The repository’s own architecture already distinguishes those concerns. citeturn181856view5turn181856view6

## What is independently verified versus reported

Several important Phase 3 claims can now be checked independently from GitHub. The final commit `df0bd6ecd7bd5c4bb49177f673fb2f3a6ef5d1b4` exists, is on the documented history, and the associated GitHub Actions run reports success with six matrix jobs. citeturn865634view0turn865634view1 The workflow itself defines the six combinations as Windows, macOS and Ubuntu across Python 3.12 and 3.14, and runs the locked dependency install, Ruff, formatting, mypy, unit tests, the studio demo and documentation validation. citeturn181856view3

The repository code also independently confirms two foundations that Phase 4 depends on. `contracts.py` uses JSON Schema Draft 2020-12 validators, canonical JSON encoding and SHA-256 digesting, while rejecting invalid contract instances; `timing.py` represents timing with Python `Fraction`, converts musical beats to ticks and samples, and validates tempo ordering. citeturn181856view0turn181856view1 The existing tests directly exercise fractional frame rates, sample conversion and contract version behaviour. citeturn181856view2

Other figures remain **repository-reported rather than independently rerun by me**. The Phase 3 test report states that 23 tests passed locally, that 10,000 events were replayed, 100 edit/restore operations were exercised, and the corrected local event-delivery p95 was 15.7893 ms. It also explicitly warns that no external host, browser, plugin, audio device, licensed software or professional session has yet been qualified. citeturn114669view0 I can verify that the GitHub Action succeeded, but I have not executed the repository on an independent machine or reproduced those performance measurements.

Licensing also appears appropriately conservative. The Phase 3 dependency report records a small locked Python runtime centred on `jsonschema`, with no paid API or audio library required, and the broader dependency register keeps audio engines, commercial libraries and professional tools as future reviewed integrations rather than bundled assumptions. citeturn114669view1turn388016view2 This is compatible with the project’s zero-mandatory-paid-API requirement.

## Phase 4 technical design recommendations

The **Score IR should remain richer than either MIDI or MusicXML**. The repository architecture already says each note should have a stable ID, rational quarter-note onset and duration, spelled pitch, octave, cents offset, ties, articulation, phrase information, written versus sounding pitch, meter grouping, tuning, tempo segments and other musical semantics. citeturn181856view5 That is the right direction because MusicXML and Standard MIDI serve different purposes: MusicXML 4.0 is an open notation interchange format designed for digital sheet music, whereas Standard MIDI Files are designed to interchange time-stamped MIDI event streams between programs. citeturn974966search6turn974966search0

Phase 4 should therefore define **two explicit projections** rather than claiming arbitrary lossless conversion:

`Score IR ↔ MusicXML 4.0 supported notation subset`

and

`Score IR ↔ Standard MIDI File supported performance subset`.

That distinction is critical. MusicXML can represent notation concepts that MIDI does not naturally encode, while MIDI represents execution-oriented controller and pitch-bend information that may not map cleanly back to notation. MusicXML’s own specification includes extensive notation, MIDI-compatible playback, percussion and other features, but the project should implement only a declared subset in Phase 4 and report unsupported constructs rather than silently discarding them. citeturn974966search6turn974966search7

For R03, I recommend the first supported **MusicXML round-trip subset** include pitched notes and rests; chords; multiple parts; multiple voices where explicitly represented; rational note durations; ties; basic articulations such as staccato, tenuto, accent and marcato; dynamics as symbolic intent; clefs; key signatures; simple and compound time signatures; tempo marks and tempo changes; barlines; written/sounding transposition; measure structure; and deterministic note/part IDs where safely preserved through extension metadata. Tuplets should initially support a deliberately limited, documented class such as triplets and other rational tuplets that are exactly representable by the internal duration model. Unsupported engraving, tablature, figured bass, complex ornaments, nested tuplets, cross-staff notation, advanced percussion engraving and layout semantics should produce structured warnings rather than silent degradation. MusicXML 4.0 is designed for broad professional notation, but implementing the full standard in one phase would be disproportionate and risky. citeturn974966search6turn974966search8

For the **MIDI round-trip subset**, the gate should preserve sounding pitch, onset, duration, tempo, time signature where encoded, track/part association, velocity, sustain, ordinary CC automation and supported pitch-bend behaviour within one tick. Enharmonic spelling, clef, ties, score voice, phrase markings and notation layout should not be treated as inherently recoverable from ordinary Standard MIDI Files unless the project deliberately stores interoperable metadata extensions; the gate should compare the MIDI *projection*, not the entire Score IR. This matches the repository’s own R03 wording, which asks for exact projected pitch, voice “where represented”, duration and tempo within one tick and requires every unsupported construct to be reported. citeturn515894view0

R07 should be treated as a separate **performance compilation stress gate**. The repository requires 100 overlapping bend, sustain and CC cases to compile twice with no stuck notes, no cross-note bend leaks, no lost endpoints and explicit rejection when channel resources are exhausted. citeturn515894view0 Standard MIDI 1.0 remains the correct baseline for this phase because it is ubiquitous and the project’s later plugin/audio layers will need it; MIDI 2.0/UMP can remain an extensibility target rather than becoming a Phase 4 blocker. The MIDI Association describes MIDI 2.0 as an extension rather than a replacement for MIDI 1.0, and UMP is designed to carry both MIDI 1.0 and MIDI 2.0 messages. citeturn974966search2turn974966search5

Indian and Western musical semantics should be represented in **tradition and instrument knowledge contracts**, not flattened into a single General MIDI taxonomy. The repository’s instrument architecture already calls for separate tradition packs, instrument definitions and patch bindings; for Indian families it explicitly mentions tonic-relative pitch, meend/gamaka, tala, bols and physical constraints such as finger travel, breath and impossible hand overlaps. citeturn181856view6 Phase 4 should therefore implement symbolic semantics for these concepts and deterministic compilation targets, while deferring claims of idiomatic professional performance quality to the later performer QA gate R06, which the roadmap assigns to Phase 6. citeturn515894view0turn515894view1

## Acceptance gates and test matrix

Phase 4 should not be declared complete merely because MIDI and XML files can be written. The repository’s official gate R03 requires **20 supported scores independently round-tripped through MIDI and MusicXML**, with exact projected pitch, voice where represented, duration and tempo within one tick and explicit reporting of unsupported constructs. R07 requires the separate 100-case overlapping controller/bend/sustain stress test. citeturn515894view0

The 20-score corpus should be intentionally diverse: monophonic melody; polyphonic piano; orchestral multi-part score; multiple simultaneous voices; tempo change; meter change; pickup/anacrusis; ties across barlines; chords; triplets; transposing instrument; dynamic/articulation markings; sustain pedal; pitch bend; continuous controller curve; Western string articulation example; bansuri-style tonic-relative phrase; sitar-style bend/meend representation; tabla tala/bol example; mixed Indian/Western ensemble; and a long rational-timing stress score. These are proposed Phase 4 fixtures, not claims about existing repository capability.

Each fixture should run four comparisons: `IR → MusicXML → IR`, `IR → MIDI → MIDI projection`, deterministic repeat export hashing, and selective-revision preservation. The comparison report should distinguish **exact**, **normalised-equivalent**, **intentionally lossy**, and **unsupported** fields. No field should disappear silently.

At least the following automated gates should be added: malformed MusicXML rejection; valid MusicXML 4.0 subset import; tempo and meter boundary tests; zero/negative duration rejection; overlapping voice tests; rational PPQ conversion; very long score drift test; channel allocation exhaustion; sustain note-off ordering; pitch-bend isolation; controller endpoint retention; stable deterministic export; selective revision of one part with unrelated part hashes unchanged; unsupported notation warnings; tradition-schema validation; unknown technique rejection; round-trip of tonic-relative Indian pitch semantics; and genuine `score.*`, `tempo.*`, `midi.*` or equivalent typed events emitted through the existing event infrastructure.

Because MusicXML is intended as an interchange standard and Standard MIDI Files as timed-event interchange, the project should validate its **declared supported subset**, not claim full conformance to every construct in either ecosystem. citeturn974966search6turn974966search0

## Copy-ready Codex Phase 4 prompt

```text
# PHASE 4 — MUSICAL CORE, SCORE IR, MIDI AND MUSICXML

## AUTHORISATION

Phase 3 is approved for progression.

Continue in the existing repository:

https://github.com/kissu06101997-oss/AI-Music-Director.git

Baseline commit:

df0bd6ecd7bd5c4bb49177f673fb2f3a6ef5d1b4

Do not create a new repository.

This Phase 4 scope MUST follow the repository's actual approved dependency-ordered roadmap, not any earlier provisional phase numbering.

The repository roadmap defines Phase 4 as:

- tempo and meter maps
- notation
- MIDI
- tradition profiles
- articulation compiler
- R03
- R07
- score-preserving patch dry run

Phase 5 is the Audio Laboratory and MUST NOT begin during this phase.

## MANDATORY PREPARATION

Before changing code:

1. Inspect git status, branch, HEAD and remote synchronisation.
2. Confirm the current baseline is the expected Phase 3 final state or document any owner changes.
3. Read:
   - AGENTS.md
   - README.md
   - docs/planning/PROJECT_STATUS.md
   - docs/planning/IMPLEMENTATION_ROADMAP.md
   - docs/planning/REQUIREMENTS.md
   - docs/planning/ACCEPTANCE_CRITERIA.md
   - docs/planning/RISK_REGISTER.md
   - docs/architecture/MASTER_BLUEPRINT.md
   - docs/architecture/COMPOSITION_ENGINE.md
   - docs/architecture/INSTRUMENT_ENGINE.md
   - docs/architecture/AUDIO_ENGINE.md
   - docs/implementation/TIMING_ENGINE.md
   - docs/implementation/REVISION_ENGINE.md
   - docs/implementation/EVENT_SYSTEM.md
   - docs/licensing/THIRD_PARTY_DEPENDENCIES.md
   - docs/licensing/PHASE_3_DEPENDENCIES.md
   - docs/validation/PHASE_3_COMPLETION_REPORT.md
   - docs/validation/PHASE_3_TEST_RESULTS.md
   - all applicable ADRs.
4. Preserve the Phase 1 research file byte-for-byte.
5. Create a Phase 4 requirements/acceptance checklist mapped at minimum to R03 and R07 and to every existing requirement materially touched by the implementation.
6. Do not silently redefine repository requirements or phase boundaries.
7. If an architectural change is genuinely necessary, record it in an ADR and update requirement/risk/acceptance documentation together.

## PERMANENT ARCHITECTURAL RULES

Maintain the existing project principles:

- local-first
- no mandatory paid LLM API
- no mandatory premium instrument
- no text-to-music service dependency
- Score IR remains authoritative
- MIDI and MusicXML are projections/interchange formats
- rational timing remains authoritative
- project revisions remain selective and traceable
- genuine studio events represent actual actions
- Indian and Western traditions are first-class
- commercial samples/plugins are never bundled
- provenance and rights metadata remain intact
- future audio engine, plugin host, DAW, film, Foley, immersive, Atmos, web DAW and 3D studio layers must be able to consume the same musical core
- do not claim Dolby Atmos support
- do not claim professional rendered performance quality
- do not begin Phase 5

## PHASE 4 PRIMARY OBJECTIVE

Implement the symbolic musical kernel that turns the Phase 3 score contract into a robust versioned Score IR with deterministic notation and performance projections.

A project must be able to:

Score IR
  -> validate
  -> transform
  -> export MusicXML
  -> re-import supported MusicXML subset
  -> export Standard MIDI File
  -> analyse/import supported MIDI projection
  -> compile articulations and expressive controller intent
  -> preserve timing and selected revision scope
  -> emit genuine studio events
  -> retain unsupported/lossy-field diagnostics

Do not use audio rendering to prove this phase.

## SCORE IR

Implement or extend a canonical, versioned Score IR supporting at minimum:

- stable score ID
- stable movement/section IDs where applicable
- stable part IDs
- stable voice IDs
- stable note/rest IDs
- cue references
- rational quarter-note onset
- rational quarter-note duration
- measure identity
- written pitch:
  - step
  - accidental/alteration
  - octave
- sounding pitch
- transposition
- cents/tuning offset where represented
- velocity/dynamic intent
- ties
- basic articulations
- phrase/group identity where applicable
- rests
- chords/simultaneous note groups
- tempo map
- meter map
- key/tonic information
- tuning reference
- instrument/tradition references
- performance intent
- lock/protected-region metadata compatible with selective revisions
- provenance/revision compatibility

Do not make floating-point values authoritative where rational musical values can be used.

Define invariants and reject invalid state, including:

- negative onset
- zero or negative duration where forbidden
- impossible measure references
- duplicate stable IDs
- invalid pitch spelling
- invalid tempo
- invalid meter denominator/numerator
- invalid transposition
- malformed voice assignment
- malformed rational values

Use migrations/versioning consistent with Phase 3 contracts.

## TEMPO AND METER MAPS

Implement first-class tempo and meter maps.

Tempo requirements:

- rational musical position
- BPM validation
- multiple tempo changes
- deterministic conversion:
  beat <-> tick
  beat <-> sample-position foundation
- preserve compatibility with existing rational timing engine
- no cumulative drift from repeated conversions

Meter requirements:

- numerator/denominator
- change at rational measure/beat boundary
- measure generation/validation
- pickup/anacrusis support
- simple and compound metres
- deterministic bar/beat addressing

Do not overwrite the existing video/frame timing model.

## MUSICXML 4.0 INTERCHANGE

Implement a documented supported MusicXML 4.0 subset.

The Phase 4 supported subset should include at minimum:

- score-partwise input/output unless repository architecture clearly requires another canonical form
- score/part identity
- part names
- pitched notes
- rests
- chords
- multiple parts
- multiple voices where supported
- rational note durations
- measures
- ties
- clefs
- key signatures
- time signatures
- tempo information
- basic dynamics
- basic articulations:
  staccato
  tenuto
  accent
  marcato
- written/sounding transposition
- deterministic ordering
- basic tuplets that can be represented exactly by Score IR, with supported classes documented

Do not claim full MusicXML implementation.

Every import/export must return a structured compatibility report containing:

- preserved fields
- normalised fields
- intentionally lossy fields
- unsupported constructs
- warnings
- errors

Unsupported MusicXML must never be silently discarded.

Defer advanced engraving/layout unless required by an existing repository gate, including examples such as:

- page/system layout fidelity
- cross-staff engraving
- tablature
- figured bass
- advanced ornaments
- arbitrary nested tuplets
- complex percussion engraving
- editorial typography
- visual glyph selection

If any deferred construct is encountered, preserve it as opaque metadata only if doing so is safe and explicitly documented; otherwise report it unsupported.

Validate generated XML against the official MusicXML 4.0 schema where practical without introducing an unsuitable or unreviewed runtime dependency.

## STANDARD MIDI FILE INTERCHANGE

Use Standard MIDI File as the Phase 4 baseline.

Implement deterministic export for the supported performance projection.

Support at minimum:

- format choice documented and justified
- PPQ/ticks-per-quarter-note
- note on
- note off
- velocity
- multiple tracks/parts
- track names
- tempo meta events
- time-signature meta events
- sustain pedal CC
- ordinary CC automation needed by the Phase 4 articulation compiler
- pitch bend
- program metadata only where it does not create a false patch assumption
- deterministic event ordering at equal timestamps
- explicit end-of-track handling

MIDI import/round-trip comparison must compare the MIDI projection only.

Do NOT falsely require plain MIDI to preserve:

- enharmonic spelling
- clef
- notation layout
- ties
- phrase markings
- arbitrary score voice identity
- tradition-specific semantics

If proprietary/project metadata is embedded in legal MIDI metadata events for stable IDs or round-trip assistance, document it clearly and ensure files remain valid Standard MIDI Files. The R03 report must separately show what survives without project-specific metadata.

Keep MIDI 2.0/UMP as a future-compatible design boundary. Do not make MIDI 2.0 a Phase 4 completion dependency unless an existing approved repository decision explicitly requires it.

## ARTICULATION AND PERFORMANCE-INTENT COMPILER

Implement a deterministic compiler from Score IR performance intent to a neutral MIDI/performance event representation.

Support:

- basic articulation mapping
- velocity intent
- dynamic/controller curves
- sustain
- pitch bend
- technique switches expressed through capability-independent semantic events
- future patch binding boundary

The compiler must NOT hard-code one commercial library's key switches.

Create a neutral semantic layer such as:

legato
staccato
tenuto
marcato
accent
tremolo where structurally appropriate
sustain
expression
dynamic curve
pitch bend
continuous pitch gesture
technique start/stop

Actual patch-specific key switches belong to patch bindings and later audio/instrument phases.

## CHANNEL AND CONTROLLER SAFETY — R07

Implement a deterministic MIDI channel allocator/compiler capable of handling independent bend/controller requirements.

The official R07 gate must compile 100 overlapping bend, sustain and CC cases twice.

Required results:

- zero stuck notes
- zero cross-note pitch-bend leaks
- zero lost controller endpoints
- deterministic repeat output
- explicit channel-exhaustion failure
- no silent stealing that alters unrelated notes
- note-off cleanup on failure/cancellation
- controller state reset where required
- sustain semantics preserved correctly

Build adversarial fixtures including:

- overlapping notes with opposite bends
- sustain crossing note releases
- nested sustain transitions
- CC curves ending on note boundaries
- simultaneous channel pressure/bend-style intent where supported
- repeated notes at identical pitch
- same-timestamp note off/on
- dense overlapping bent notes
- deliberate channel exhaustion

If MIDI 1.0 cannot encode a requested independent expression case without unsafe channel allocation, fail clearly and return a structured limitation instead of degrading silently.

## INDIAN AND WESTERN TRADITION PROFILES

Implement tradition-profile contracts as musical semantics, not audio assets.

At minimum create extensible profiles demonstrating:

Western/common-practice or orchestral semantics:
- written versus sounding transposition
- pitch spelling
- articulation vocabulary
- phrase/voice concepts
- instrument-range hooks

Indian semantics:
- tonic/sa reference
- swara-compatible pitch role representation
- tala/cycle metadata
- bol/stroke vocabulary hooks for percussion
- meend/continuous pitch gesture
- gamaka/ornament intent as structured semantics
- drone/tonic relationship
- tradition/subtradition identifier
- review-owner or provenance field

Do not pretend one generic "Indian" rule set covers every Hindustani, Carnatic, folk or regional tradition.

Make profiles extensible and versioned.

Do not claim performer-level idiomatic quality in Phase 4. That belongs to later musical QA and performer validation.

## SCORE-PRESERVING PATCH DRY RUN

Implement the roadmap's score-preserving patch dry run without loading an actual plugin.

Demonstrate:

1. A Score IR part references a semantic instrument.
2. A mock/local patch capability manifest is bound.
3. The articulation compiler maps supported semantic techniques to mock patch actions.
4. Unsupported patch techniques are reported.
5. The canonical Score IR remains byte-for-byte or canonically semantically unchanged except for explicitly separate binding metadata.
6. Swapping the mock patch binding does not rewrite the composition.
7. Rights/licensing metadata remains separate from score semantics.
8. Genuine events are emitted for the binding/compile actions.

Do not scan or host VST3/AU/LV2 plugins yet. That is Phase 5 work.

## R03 ROUND-TRIP CORPUS

Create at least 20 deterministic supported score fixtures.

The corpus must include, at minimum:

1. monophonic melody
2. polyphonic piano
3. orchestral multi-part score
4. explicit multiple voices
5. tempo change
6. meter change
7. pickup/anacrusis
8. ties across barline
9. chordal writing
10. supported tuplet
11. transposing instrument
12. articulation/dynamic notation
13. sustain pedal
14. pitch-bend performance projection
15. continuous CC curve
16. Western string articulation example
17. tonic-relative Indian melodic phrase
18. meend/continuous-pitch Indian example
19. tabla/tala/bol symbolic example
20. mixed Indian/Western ensemble plus long-duration rational timing

For every fixture:

A. Score IR -> MusicXML -> Score IR
B. Score IR -> MIDI -> MIDI projection comparison
C. repeat export determinism
D. schema validation
E. compatibility report
F. event history
G. selective revision safety where applicable

R03 PASS CONDITION:

- 20 supported scores pass.
- Projected pitch is exact.
- Voice is exact where the interchange format represents it.
- Duration is within one MIDI tick.
- Tempo is within one MIDI tick equivalent / exact canonical representation where possible.
- No silent unsupported construct.
- Every unsupported construct is reported.
- Lossy projection is explicitly labelled.
- Original canonical Score IR remains recoverable from project revisions even where an interchange format is lossy.

Store machine-readable R03 evidence.

## SELECTIVE REVISION PROOF

Use the existing Phase 3 revision infrastructure.

Create a deterministic test such as:

- score contains piano, violin, cello and tabla
- revise only cello bars 17-24
- modify notes/articulation/performance intent in that scope
- verify unrelated part hashes remain unchanged
- export a new MusicXML and MIDI projection
- restore the prior revision
- verify canonical state returns exactly

Emit real revision and score events.

Do not regenerate unrelated parts.

## GENUINE STUDIO EVENTS

Extend the existing event model only as necessary.

Emit typed events for actual operations, for example:

score.created
score.note.created
score.note.changed
score.part.changed
tempo.changed
meter.changed
notation.imported
notation.exported
midi.compiled
midi.exported
midi.imported
articulation.compiled
tradition.profile.applied
patch.binding.validated

Names may differ if the repository already defines a naming convention.

Events must originate from real completed operations, not decorative progress.

Preserve correlation, causation, project and revision identifiers according to the Phase 3 event model.

## CLI

Extend the existing studio CLI rather than creating a parallel executable.

Add commands appropriate to the architecture, for example:

studio score inspect
studio score validate
studio score export-musicxml
studio score import-musicxml
studio score export-midi
studio score inspect-midi
studio score roundtrip
studio tradition list
studio tradition inspect
studio performance compile
studio patch dry-run

Follow existing CLI conventions if they differ.

Machine-readable JSON output must be available for automated validation.

## DEPENDENCIES AND LICENSING

Prefer a small implementation.

Before adding any MIDI or MusicXML package:

- determine whether the functionality can be implemented safely with the standard library/current dependencies
- inspect upstream licence
- pin exact version
- inspect transitive dependencies
- record notices and redistribution implications
- update lockfile
- update Phase 4 dependency review

Do not adopt a large framework merely for convenience.

Do not add any paid API, commercial instrument, commercial notation application or cloud service requirement.

The project licence remains an owner decision unless the repository now explicitly records approval.

## TESTING

Add unit, integration, property/adversarial and end-to-end tests covering at minimum:

- Score IR schema
- Score IR migrations
- rational onset/duration validation
- tempo changes
- meter changes
- pickup bars
- beat-to-tick conversion
- long-duration drift
- MusicXML export
- MusicXML import
- MusicXML schema validation where applicable
- unsupported MusicXML warning/error behaviour
- MIDI file validity
- deterministic MIDI ordering
- MIDI import/projection
- tempo meta events
- time-signature meta events
- note on/off pairing
- sustain semantics
- pitch-bend isolation
- CC endpoint retention
- channel exhaustion
- 100 R07 stress cases compiled twice
- 20 R03 score fixtures
- tradition-profile validation
- Indian tonic-relative semantic representation
- tala/bol metadata
- meend continuous-pitch semantic representation
- Western transposition
- patch dry run
- selective revision
- event emission
- CLI commands
- unchanged Phase 3 regression suite

No flaky randomness.

Any randomised/property test must have deterministic seeds recorded in failure output.

## CROSS-PLATFORM CI

Preserve the existing supported Python/OS matrix unless repository evidence requires a justified change.

Run Phase 3 regressions plus the new Phase 4 musical-core suite.

Do not introduce a dependency on:

- audio hardware
- MIDI hardware
- commercial DAWs
- VST/AU/LV2 plugins
- MuseScore
- Dolby software
- premium instruments
- network APIs

for the mandatory Phase 4 CI gate.

Optional interoperability probes may be documented separately but cannot replace deterministic core tests.

## DOCUMENTATION DELIVERABLES

Create or update documentation appropriate to the existing repository structure, including at minimum:

docs/implementation/PHASE_4_IMPLEMENTATION_PLAN.md
docs/implementation/SCORE_IR.md
docs/implementation/TEMPO_AND_METER.md
docs/implementation/MUSICXML_INTERCHANGE.md
docs/implementation/MIDI_INTERCHANGE.md
docs/implementation/ARTICULATION_COMPILER.md
docs/implementation/TRADITION_PROFILES.md
docs/validation/PHASE_4_TEST_RESULTS.md
docs/validation/PHASE_4_COMPLETION_REPORT.md
docs/planning/PROJECT_STATUS.md

Also update:

- requirements traceability
- acceptance criteria evidence
- risk register
- dependency/licensing review
- ADRs if implementation decisions change architecture
- CLI reference
- README only where current user-facing status changes

Document the supported MusicXML and MIDI subsets precisely.

Include a machine-readable compatibility/round-trip report.

## INCREMENTAL COMMIT PLAN

Use focused commits. A suggested sequence is:

1. Phase 4 contracts and Score IR invariants
2. tempo/meter/rational musical timing
3. MusicXML supported subset and fixtures
4. MIDI supported subset and deterministic compiler
5. articulation/channel allocator and R07 safety
6. Indian/Western tradition profiles
7. score-preserving patch dry run
8. CLI/event/revision integration
9. R03/R07 end-to-end validation and cross-platform CI
10. documentation, dependency review and completion report

Adjust commit boundaries if the repository structure makes another grouping clearer, but do not collapse the whole phase into one opaque commit.

Run the relevant tests before every commit.

Use normal push only.

Never force-push.

## PHASE 4 ACCEPTANCE GATE

Do not declare Phase 4 complete unless ALL of the following are true:

- Phase 3 regression tests still pass.
- Score IR is versioned and validated.
- Rational timing is preserved.
- Tempo and meter maps work.
- 20 supported R03 fixtures pass the documented MusicXML and MIDI projections.
- Unsupported constructs are reported, never silently discarded.
- R07 100-case stress suite passes twice.
- Zero stuck notes occur in R07.
- Zero cross-note bend leaks occur in R07.
- Zero controller endpoints are lost in R07.
- Channel exhaustion is explicitly rejected.
- Selective score revision preserves unrelated artefacts.
- The patch dry run leaves the canonical score unchanged.
- Indian and Western semantic profiles are represented without commercial-library assumptions.
- Genuine studio events are emitted.
- CLI functionality is tested.
- Dependencies and licences are reviewed and locked.
- Mandatory CI requires no network API, paid service, DAW, plugin or audio device.
- Documentation accurately matches implementation.
- GitHub Actions pass on the supported matrix.
- repository is pushed and working tree is clean.

Record anything untested as unverified.

## COMPLETION REPORT

At completion provide:

1. executive summary
2. exact baseline and final commit
3. files created/modified
4. Score IR design
5. supported MusicXML subset
6. unsupported MusicXML constructs
7. supported MIDI subset
8. intentionally lossy MIDI semantics
9. R03 20-fixture results
10. R07 100-case results
11. timing/drift results
12. tradition-profile coverage
13. selective-revision proof
14. patch dry-run proof
15. event evidence
16. CLI additions
17. dependency/licensing changes
18. actual test count and results
19. GitHub Actions matrix results
20. known bugs and limitations
21. unresolved architectural decisions
22. Phase 5 readiness assessment

Distinguish:
- implemented and tested
- implemented but not externally interoperated
- proposed/future
- unsupported

Do not claim professional instrument rendering, plugin compatibility, DAW compatibility, Atmos capability or expressive performer quality.

STOP AFTER PHASE 4.

Do not begin Phase 5 Audio Laboratory without explicit owner approval.
```

## Expected limitations after Phase 4

Even a successful Phase 4 should still leave several capabilities deliberately unfinished. There will be no verified VST3/AU/LV2 hosting, no actual sampled-instrument playback, no independent stems, no professional expressive performer validation and no audio-quality judgement; the roadmap places those across later Audio Laboratory and Director/Performance phases. citeturn515894view1 Likewise, Atmos, the web DAW and the 3D studio remain much later phases, so the symbolic core should expose stable contracts for them without implementing them now. citeturn515894view1

The most important Phase 4 success criterion is therefore not “it makes music sound professional”. It is that **the same musical work can be represented precisely, edited selectively, projected honestly into MIDI and MusicXML, carry Indian and Western semantic intent, and survive round trips without silent corruption inside the declared supported subset**. That is the architectural prerequisite for every later instrument, rendering, film, spatial and visual system in the project. citeturn181856view5turn181856view6turn974966search6turn974966search0