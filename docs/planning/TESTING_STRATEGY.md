# Validation protocol

Run schema and deterministic unit fixtures per change. Run integration tests on each merge, audio goldens per platform build, and hardware, listening, security and installer suites before each compatibility claim. Save revision, seed, fixture checksum, OS/CPU/GPU, driver, tool versions, flags, sample rate, buffer, raw results, expected tolerance and reviewer. Record pass, degraded, fail or untested. Degraded cannot pass a hard gate.

## Fixture portfolio

- Foundation includes unknown fields, future major, migration, duplicate command, corrupt blob, partial transaction and denied tool cases. Validate schema examples independently of generators.
- Music includes tempo ramps, pickup, ties, meter change, microtonal overlap, tabla cycle, bow changes and sustained pedal. Use independent notation and MIDI readers. Check projected semantics before listening.
- Audio includes impulses, silence, inverted pairs, tone bursts, stereo and multichannel layouts, delay-changing sidechain and release tails. Compare aligned PCM exactly only for locked deterministic builds. For variable synths use ten renders and require onset within 10 ms, RMS within 1 dB and octave-band energy within 2 dB for active bands against a reviewed reference. Document exceptions before testing.
- Plugin matrix records binary and patch hashes, architecture, OS, scan, instantiate, MIDI, automation, state restore, latency, offline, real-time and crash recovery at both R09 rates. Require all advertised cells to pass.
- Film uses cleared CFR and variable-rate clips, dialogue masks, known hits and an edit list. Count one detection per labelled cut. F1 = 2TP/(2TP + FP + FN). For the feature test resume a 90-minute synthetic timeline with ≥60 cues after restart, insert one second in reel two and verify every surviving anchor and unaffected stem hash.
- Listening uses blind order, matched level within 0.2 LU, independent scores from 1 (unusable) to 5 (release ready), issue timestamps and recorded adjudication. No averaging away a blocking defect.
- Performance uses 16, 32 and 64 GB reference tiers with actual CPU, disk throughput and GPU recorded. Measure p95 event lag, p99 callback duration, underruns, peak memory and render speed. Count missed callbacks separately. Simulate low disk, GPU loss, offline operation and freeze/unload/proxy recovery.
- Spatial uses axis impulses, moving sources and malformed UIDs. Record target profile, independent reader, channel order and headphone path. Keep licensed test reports separate.

## End-to-end sign-off

Run the Phase 1 scenarios at lines 1292–1313. Idea-only and no-premium require a 120 s cue ±10 ms excluding separately marked tail, four to eight non-silent parts, MIDI, MusicXML, stems, mix, WAV, licence ledger and provenance. Repeat the cello edit and restore. Clip and feature require R05/13/14 and the recovery exercise. Instrument swap and professional session require R10/35. Open spatial requires R16/18 without vendor tools. Licensed Atmos requires R17. Multi-host requires R27/28. Repeat offline baseline on each OS. No synthetic test establishes creative excellence.
