# Phase 5 acceptance checklist

All boxes remain open for production. Existing R08, R09 and R11 are mandatory. Added tolerances below are proposed fixture targets, subject to review, not general mastering standards. Mark missing hardware or rights unverified. Preserve raw metrics and never count a skip as a pass.

| Gate | Required evidence |
|---|---|
| [ ] R08 real instrument | Per enabled backend scan, load approved patch, play, automate, save, reopen and print. Identify engine, bank, preset and actual output digest. Negative control with missing patch fails clearly and preserves score |
| [ ] R09 matrix | VST3 Windows/macOS/Linux, LV2 Linux and AU macOS, 44.1 and 48 kHz each. Inject a controlled crash and hang per format with zero controller exits, persistent quarantine, no partial publication and successful clean worker recovery |
| [ ] R11 device | Ten-minute 48 kHz digital loopback, zero dropped blocks, compensated offset ≤1 sample. Log interface, driver, device clock, period and measured drift. Three identical PCM renders on a declared deterministic configuration |
| [ ] Format and validity | Reopen with independent reader. Exact rate, depth, frame count, ordered channels, time reference and expected metadata. Zero NaN/Inf, integer clipping or samples ≥0 dBFS on conservative reference mix |
| [ ] Sound and silence | Per approved active test region RMS above −60 dBFS and peak above −40 dBFS. Flag unexpected silence below −80 dBFS for 100 ms during expected sustain. Label intentional rests and decays |
| [ ] Timing | Exact scheduled frame for native event log. Impulses align within one sample after compensation. For fast attacks measure first 5 ms RMS window above −45 dBFS, error ≤10 ms against annotated reference. For bowed or breath attacks predeclare measured attack window per patch |
| [ ] Pitch and expression | On stable A4 or approved Sa use a calibrated pitch estimator over central 500 ms. Error ≤5 cents against declared tuning, excluding unpitched and intentionally modulated regions. Test bend trajectory at five anchors within 10 cents on capable calibrated patch. Verify endpoint and R07 isolation |
| [ ] Articulation | Paired soft/loud notes on designated dynamic test patch differ by ≥3 dB RMS. Same pitch staccato/tenuto fixture has shorter measured release envelope for staccato. Verify correct mapped actions and blind listening. Missing articulation must block or require explicit fallback |
| [ ] Release | Zero unresolved active voices or pedal holds after cleanup. Confirm full natural release and 2 s quiet drain or declared tail. Flag 30 s cap. Test cancel, seek, repeated pitch and missing note-off |
| [ ] Stems | Eight genuine named instrument stems at shared origin and padded end, one basic unity reference sum. No solo leakage on muted-track fixtures. Aligned float sum residual below −90 dBFS peak against linear reference with returns counted once |
| [ ] Repeat and recovery | Hash PCM separately from header dates. For declared variable patches run ten takes, use the existing [test protocol](../planning/TESTING_STRATEGY.md) and freeze the selected take. Kill during render and disk-write simulation, then reopen with old verified head |
| [ ] R25/26/35 foundations | Swap cleared binding without changing canonical score hash. Revise only cello 17–24, prove unrelated part and independent stem hashes unchanged, print affected descendants and restore original hashes |
| [ ] R20/29/34 | Every artifact resolves to source digest, licence, grant, human decision, revision, plan, engine, parameters, output and QC. Denied export has no file. Replay shows one committed result per job and no successful event for failure |
| [ ] Twin contract | Replay 500 applied actions, seek through a sustained note, force one disconnect and compare snapshot hashes. Zero stale actions or stuck poses. Visible skew measurement remains R24 |
| [ ] Resources | Log wall/audio duration, real-time factor, CPU, RAM high-water, disk reads, cache misses and underruns. Run 1/2/4-worker cold and warm trials, fail on unhandled exhaustion. Measure 48 kHz / 256 callback p99 <4 ms as development target. Keep full R33 soak in Phase 14 |

## Listening is independent

Use authorized acoustic references with matched phrase, tuning, dynamics and room context. Randomize A/B order and repeat 20% as hidden duplicates. Match level within 0.2 LU except intentional dynamics tests. Record playback chain and listener calibration. Two qualified players per relevant tradition rate ten phrases for timbre, attack, release, bow/breath or stroke mechanics, ornament trajectory, tuning, idiom and playability. Two engineers review isolated and in-context stems for clicks, phasing and masking. Use 1 unusable, 3 plausible with issues, 5 release ready. Record timestamps, confidence, disagreement and corrective action. Escalate critical defects even if median ≥4. This informs later R06 and R12. Waveform success alone never establishes professional quality.
