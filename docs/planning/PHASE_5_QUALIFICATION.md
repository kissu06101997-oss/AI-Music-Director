# Final qualification checklist

Baseline f0a5378, origin/main matched. 51 regressions passed. Verified 28 existing production file hashes before edits. Keep existing evidence and release gates.

- [x] R09 identify and host polyphonic VST3, LV2 and Apple instrument paths. Check optional CLAP, controls, state, two rates and periods, tails, watchdog, quarantine, recovery and native containment separately.
- [x] R11 evaluate digital routes, capture 600 seconds, verify channel identity, gaps, timing, clocks, latency, recovery and physical limits.
- [x] R08 audit all eight instruments. Test pitch, spectra, attack, decay, release, dynamics, polyphony, transitions, controllers, repeatability and noise. Compare pre-change prints.
- [x] Review tabla and veena mechanics, reference rights and sample strategies. Preserve qualified mappings and improve supported behaviours.
- [x] Produce listening examples, updated ensemble and stems, review forms, provenance and five-level evidence matrix.
- [x] Measure concurrency, memory, CPU, speeds, block timing, long prints and recovery. Separate offline from live.
- [x] Recheck all original gates, cross-platform CI, limitations, status, owner dependencies and Phase 6 recommendation. No Phase 6 work.

Checked items above track completed investigations. The [acceptance ledger](../validation/PHASE_5_FINAL_QUALIFICATION_REPORT.md) identifies the remaining obligations.

- [ ] Physical digital pair, identified driver, synchronized clocks, xruns and calibrated live timing.
- [ ] Native sandbox denial, broader host state and live device reconfiguration.
- [ ] Streaming under pressure, cache instrumentation and live callback timing.
- [ ] Independent pitch rechecks, complete pedal and release fault coverage, controlled reference corpus, qualified listening and owner review.
