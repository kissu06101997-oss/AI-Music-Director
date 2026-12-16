# Listening packet and blank review sheets

No human ratings have been collected. Use the project-local folder `renders/Qualification/Listen`. All 17 files are stereo 48 kHz PCM16 listening copies with the same 3× linear gain and triangular dither. Do not use these for null tests or assume perceptual level matching. [File hashes](PHASE_5_FINAL_FILES.json) are relative to renders.

| File base | What to audition |
|---|---|
| Piano, Violin, Cello, Bass, Percussion, Synth, Tabla, Veena | Each 24 s study has soft, medium, loud at 0, 2, 4 s, range endpoints at 6 and 7, technique or repeated standard at 8, expression at 10, overlapping voices at 12, phrase at 14 and closing gesture at 18. Percussion is marimba. Piano includes pedal, synth sweeps cutoff, veena uses pluck and continuous gamaka. |
| Bass-before, Violin-before, Tabla-before, Veena-before | Compare with the same named study after correction. Check tuning, decays, bright partials and note boundaries. |
| TablaVocabulary | At 14 s in quarter-second steps hear Dha, Dhin, Na, Tin, Tun, Ta, Te, Ge with pressure, Ke and a combination. |
| Mix-Original, Mix-Revised | 84 s Evening Courtyard prints. Compare cello attacks from 40 to 60 s, including the release into the next phrase. |
| Cello-bars17-24-Original, Cello-bars17-24-Revised | Same 20 s region soloed, trimmed at the bar boundary. Inspect full tails in the masters. |

The float studies and plans are under `renders/Qualification/Final` and `Before`. Eight independent float BWF stems and unity sum are in `renders/EveningCourtyardFinal/Original`. Revised contains the new cello and mix, and references the seven unchanged originals. Scores, MIDI, events, binding manifests, revision comparison and replay evidence accompany the production.

## Administration

Prepare ten matched phrases per relevant tradition with cleared recordings at the same tuning, articulation, dynamics and comparable room. The current studies and unmatched previews alone are insufficient. Use two qualified players per relevant tradition and two engineers. Keep identities and consent records private. Randomize A/B with a recorded seed, add two hidden repeats per ten, counterbalance order and match within 0.2 LU except intentional dynamic comparisons. Keep the key away from listeners until collection. Collect independent ratings and reconcile disagreements. Flag any critical defect even with median ≥4. Use 1 unusable, 3 plausible with issues, 5 release ready. Record N/A and a reason for inapplicable items.

### Session sheet

| Field | Entry |
|---|---|
| Anonymous reviewer ID, role, instrument, tradition, experience | |
| Date, consent, calibration, playback chain, room, level and fatigue | |
| Trial ID, opaque A/B IDs, time range, phrase and tuning | |
| Coordinator only, source hashes, permissions, seed, offsets, measured LU difference and hidden repeat key | |

### Player sheet per trial

| Rating 1–5 | A | B | Timestamp, confidence and reason |
|---|---|---|---|
| Timbre and resonance | | | |
| Attack and release | | | |
| Stroke, pluck, bow, pedal or hand behaviour | | | |
| Tuning and transitions | | | |
| Gesture trajectory, idiom and playability | | | |
| Dynamics and overall preference | | | |

### Engineer sheet per trial

| Check | Solo and mix IDs | Rating A/B | Critical, time, confidence and remedy |
|---|---|---|---|
| Clicks, clipping, discontinuities and noise | | | |
| Phase, width, image and masking | | | |
| Tails, onset and stem leakage | | | |
| Revision audibility and unintended changes | | | |

### Owner decision

| Field | Entry |
|---|---|
| Revision, hashes, preferred take and musical reason | |
| Critical timecodes, disagreement and requested edits | |
| Decision for local use, retest scope, owner and date | |
| Panel completeness, duplicates, follow-up and sign-off | |

Record one sheet per trial. Owner preference, musician qualification, distribution approval and phase authorization are separate decisions.
