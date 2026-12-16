# Phase 4 validation | 16 December 2026

At software commit 7a291629197450f6310c2f1d58e7aff3a8408573, Windows AMD64 CPython 3.14.4 ran **42 tests in 18.272 s, all passing**. [Local output](PHASE_4_UNITTEST.txt). All 23 earlier tests remained intact. The 19 new tests comprise four score/clock tests, two XML tests, five performance tests, five boundary tests, one CLI integration, one R03 corpus runner and one R07 stress runner. The fixture counts below are iterations within tests.

| [CI run 49743305891](https://github.com/kissu06101997-oss/AI-Music-Director/actions/runs/49743305891) | Python 3.12 | Python 3.14 |
|---|---|---|
| Windows | pass | pass |
| macOS | pass | pass |
| Ubuntu | pass | pass |

CI installs with the existing lock, runs Ruff, format check, mypy, unittest, foundation demo and document verification. No external API, XSD download, hardware or paid account is needed for musical tests. A separate Windows wheel installation exercised project creation, score creation and both round trips. Local Phase 2 probe and original report digest passed. The earlier audio smoke test is not musical-core evidence.

## R03

[JSON evidence](R03.json) · [fixture source](../../tests/corpus.py)

All 20 scores passed notation and SMF round trips. For each fixture compare the notation fields, projected voices, score and part names, IDs, note pitch, exact rational length and ties. Compare decoded SMF to the compiled stream and independently pair attacks/releases against expected score timing, velocity and sounding note. Verify tempo in integer microseconds, meter and track names. No private metadata. Exports are byte-stable on repetition. Each case validates the score, records six correlated projection actions, checks selective change and restores the original canonical document. Per-case reports are ordered XML export, XML import, MIDI export, MIDI import.

Cases 1–10 cover melody with rests, piano, orchestral parts, voices, tempo, meter, pickup, barline tie, chords and triplets. Cases 11–20 cover transposition, dynamics and marks, pedal, bend and cents, expression curve, string legato, bansuri roles, sitar meend, tabla cycle/strokes and a long combined ensemble including gamaka. All projected pitch and represented voice checks passed. The first 19 scores had zero tick error. Maximum absolute onset or length error was 2/7 tick in case 20, below one tick. Tempo fixtures were exact. Sample inverse checks extend to 9000001/3 quarter notes.

The mixed score uses 256 bars of 64/4 to reach over 16383 quarters. Only cello17 through cello24 changed to accent with velocity 96. Piano, violin, tabla and veena hashes were unchanged. Revised XML and MIDI were exported and re-imported. Only the cello MIDI track changed. The basic patch reported missing accent. The extended patch mapped it. Both returned the same canonical SHA-256 and the original snapshot was restored.

## R07

[JSON evidence](R07.json) · [workload and audit](../../tests/stress.py)

All 100 cases compiled twice with identical plans. Per pass the independent channel state machine checked 1676 note lifetimes and 10056 explicit control points, including opposing and repeated pitch, nested pedal intervals across voices, overlapping releases, endpoints and immediate retriggers. Results were zero stuck notes, zero cross-note bend leaks and zero lost endpoints. A separate sixteenth simultaneous channel request failed explicitly. A dense serialized case was decoded and checked for 180 control points. Cancellation and malformed sustain were rejected without publishing partial streams. Channel pressure and live-device cleanup are unverified.

## Reproduction

Run uv sync --locked and uv run --locked python -m unittest -v. R03 and R07 tests regenerate reports in memory and compare them with the committed JSON. For the optional [schema probe](check_musicxml.py), obtain musicxml.xsd, xml.xsd and xlink.xsd from the [v4.0 schema directory](https://github.com/w3c/musicxml/tree/v4.0/schema) into .local/xsd. Run from repository root with a separate Python containing lxml 6.1.1 for the second command.

```text
uv run --locked python -c "from tests.corpus import run_corpus; run_corpus('.local')"
python docs/validation/check_musicxml.py
```

The probe matches fixture hashes and resolves the two schema imports locally. [All 20 generated XML files passed](MUSICXML_XSD.json). The suite also reads hand-authored XML and hand-encoded MIDI. Full MusicXML conformance, independent SMF software playback, notation-editor layout, physical devices and professional listeners were not tested.
