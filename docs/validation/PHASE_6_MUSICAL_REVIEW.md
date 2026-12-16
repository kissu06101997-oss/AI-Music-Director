# Phase 6 listening and musical assessment

**Technical drafts ready for review.** No artist, engineer or owner rating has been entered. The following observations come from score, task, signal and revision records. They do not establish emotional effect, acoustic fidelity or idiomatic authenticity.

## First listen

Open `renders/Director/Listen` locally. Every full mix has a four-second drain. For unmodified stems and notation use `renders/Director/NAME/Original` and the corresponding LanternRiver/Revised directory. The stored scores retain details lost in interchange. Consult Projection.json alongside Score.mid and Score.musicxml.

| Selection | Musical aim and measurable evidence | Review questions |
|---|---|---|
| LanternRiver.wav | 48 bars at 96 BPM. The brief divides departure, suspense, hope and triumph into 30 s spans. Alternating veena and violin entries over a shared tonal center. Eight instruments, 888 notes | Does the returning idea remain identifiable across the handoffs? Does the final tonic resolve the tension? Check for mechanical repetitions and masking |
| LanternRiver-Revised.wav | Cello alone changes in bars 17–24, 00:40–01:00. Sixteen normal attacks at velocity 49, marked piano. Dry integrated change −0.1 LU. Stem difference RMS −46.7936 dBFS in the interval | Does the softer line leave space for the main voice without losing the response? Check the following release through 01:02 |
| LanternRiver-Cello.wav and LanternRiver-Revised-Cello.wav | Isolated 20 s cuts with the same threefold linear listening gain and 16-bit conversion. Compare master pairs for balance | Check bow changes, intonation and release. The bass and cello pitch screens remain open |
| GlassKites.wav | Western five-player miniature, 104 BPM. Piano inversions, violin contour, cello response and delayed bass and marimba entries | Check register, voice crossing, bow feasibility and whether the cadence clarifies the arc |
| RainSteps.wav | Bhupali-based study, 88 BPM. 58 veena notes and 65 tabla strokes, with modeled meend and group accents | Check descent, arrival at sam, bol choice, stroke spacing, slides and the drone relationship |
| MorningBird.wav | Hamsadhwani-based study, 112 BPM. 58 veena notes with gamaka envelopes under an eight-beat grouping | Assess ornament direction, phrase endings and cycle emphasis. Marimba is an arrangement color. No mridangam mapping is claimed |

The automated review returned no quiet-attack correction requests for these candidates. The cello change was a host-directed demonstration of a feedback request. No listening preference is inferred. [Comparison](PHASE_6_COMPARISON.json) found no flagged alignment or polarity window in the changed passage. Seven independent stems were identical, while dependent bus and final print processing were recomputed.

## R06 performer protocol

Use `renders/Review6/GlassKites`, `RainSteps` and `MorningBird`. Each has ten numbered excerpts and an empty Ballot.json. Eight contextual two-bar excerpts and two isolated four-bar parts focus attention on playability. Include the related full score, phrase grouping and clean stems for context. Have each of two qualified performers per tradition independently rate all ten examples for idiom and playability on a 1–5 scale. Record qualifications, date, build, part, bar, frame and all impossible gestures. Evaluate bow changes, breath feasibility where applicable, tala, bols, meend and gamaka. The wind budget is symbolic. A requested acoustic breath demonstration needs a qualified instrument and separate evidence.

Require medians of at least 4 for both dimensions and zero unresolved impossible gestures. Preserve individual ratings and adjudication. Reprint corrected examples and retest. Reviewer identity and completed forms stay private. Keep Q2 and Q6 open until the required independent comparisons and reviews also exist.

## R12 blind engineer protocol

The coordinator retains `renders/Review6/CoordinatorOnly.json` and Inventory.json. Give each engineer only a copy of their own Engineer1 or Engineer2 folder. Keep the key, version labels, original audio and this guide away from reviewers during the trial. Confirm calibrated playback, reviewer identity, monitoring chain, fixed gain and quiet conditions. Randomized A/B order is separate per folder. Four different five-second comparisons plus one hidden repeat make five trials. Both versions were trimmed from stereo masters and independently level matched around −24 LUFS. The maximum observed difference rounded to 0.0 LU at meter resolution in each set. The limit is 0.2 LU.

For each trial log A, B or no preference, first and exclusive last local frame within 0–240000, severity, issue and a brief reason. Include placement, audibility, dynamics, transient damage or artifacts. Retain the first assessments before revealing identities. Inspect repeat consistency, reconcile findings, and convert local frames using the key's startFrame. Record each timed issue against its exact revision. Review the original levels separately for intentional dynamic differences. A contradiction or critical defect requires investigation and a repeat. Never transform an empty form into an approval.

[Packet readiness](PHASE_6_PANEL.json) records the source manifest and inventory digests. The [generator](../../tests/review_lab.py) creates new private randomized labels each run. Keep the original key with its own folder. Zero engineer ballots and zero performer ballots have been received.
