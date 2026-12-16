# Release gates by [requirement](REQUIREMENTS.md)

These are proposed engineering thresholds, not measured product results. Phase is the full gate deadline. Test earlier slices as soon as available. Record fixture IDs, versions, hardware, raw evidence and reviewer per [test protocol](TESTING_STRATEGY.md). Missing evidence is untested. Optional skips cannot earn a compatibility badge.

| ID | Phase | Pass condition |
|---|---|---|
| R01 | 6 | Run one brief through all 21 roles in the Phase 1 table, including explicit skips. Every active role has a named input, output and accountable reviewer. |
| R02 | 3 | Replay 100 duplicate requests, kill one worker and inject a dependency cycle. One published result per request, bounded retries and zero cyclic dispatches. |
| R03 | 4 | Round-trip 20 supported scores through MIDI and MusicXML independently. Exact projected pitch, voice where represented, duration and tempo within one tick. Report every unsupported construct. |
| R04 | 6 | Flag all 10 planted transposed eight-note quotations before render. At most two flags in 20 unrelated controls. Reviewer records disposition and reference permission. |
| R05 | 7 | On three annotated clips at 24, 25 and 30000/1001 fps, cut F1 ≥0.90 within one frame. All approved hits, starts and ends within 10 ms, zero unapproved dialogue overlaps. |
| R06 | 6 | Two qualified performers per tradition rate ten phrases each ≥4/5 median for idiom and playability. Include meend, tala and bols, bowing and breath. No unresolved impossible gestures. |
| R07 | 4 | Compile 100 overlapping bend, sustain and CC cases twice. Zero stuck notes, cross-note bend leaks or lost endpoints. Reject channel exhaustion explicitly. |
| R08 | 5 | Scan, load, play, automate, save, reload and render one approved patch per enabled backend. A missing patch produces an actionable error with score intact. |
| R09 | 5 | Pass the plugin laboratory at 44.1 and 48 kHz on VST3 Windows/macOS/Linux, LV2 Linux and AU macOS. Inject timeout and crash per format with zero controller exits. |
| R10 | 9 | Import eight aligned stems into Ardour and REAPER separately. Reopen native session and export unity stems with offset ≤1 sample and all track identities preserved. |
| R11 | 5 | Record ten minutes of loopback at 48 kHz. Zero dropped blocks, measured offset after compensation ≤1 sample on digital loopback. Three deterministic offline renders have identical PCM. |
| R12 | 6 | Locate 12 seeded faults across clips, silence, polarity and offsets within one analysis window. Two engineers review level-matched blind A/B and log timed findings before release. |
| R13 | 7 | For 20 approved actions deliver separate Foley, ambience and designed SFX stems. Every transient within 10 ms of its approved offset and every asset traced. |
| R14 | 7 | Restore five authorised noisy lines. Preserve originals byte-for-byte, align within 10 ms, and obtain two editors’ intelligibility scores ≥4/5 per line with no lost words. |
| R15 | 6 | Reopen an eight-track automated mix with sidechain and returns. Pre-master unity stem residual below −90 dBFS peak. Broadcast fixture −23 ±0.5 LUFS and ≤−1 dBTP. |
| R16 | 8 | Route labelled impulses through stereo, 5.1, 7.1.4, first-order Ambisonics and binaural paths. All channels and axes match fixtures, two finite headphone channels and no unexplained swaps. |
| R17 | 10 | Without entitlement block all official exports. In each claimed licensed configuration reopen a bed plus two moving objects with all IDs mapped, approved rerender and destination QC receipt. |
| R18 | 8 | Read back three ADM files in independent tooling. Zero unresolved UIDs, channel or duration mismatches. Reject damaged mapping. Match reference speaker PCM within −80 dBFS peak residual on fixed reference settings. |
| R19 | 6 | Pass all chosen meter reference vectors within published tolerances and reject one corrupted fixture per hard QC rule. No export after a hard failure. |
| R20 | 3 | Replay 10000 durable events with duplicates and one forced disconnect. Identical state hash, no sequence gaps after recovery. Local p95 commit-to-client ≤100 ms. |
| R21 | 11 | Using keyboard and pointer independently complete import, spot, edit note, automate, mix, spatial edit, compare, approve and export. Reopen with identical revision and render hashes. |
| R22 | 12 | Navigate all listed rooms, inspect objects and request an edit in both GPU modes. ≥30 fps median for ten minutes on declared test GPU. Headless render hash unchanged. |
| R23 | 12 | Replay 100 job transitions including stalls, cancellation and rejection. Exactly matching station state after each and zero invented progress updates. |
| R24 | 12 | Compare 500 timed key and drum events with displayed frames. p95 absolute skew ≤50 ms after calibration, zero held keys after seek or disconnect. |
| R25 | 6 | Change only cello bars 17–24. Reject stale approval, preserve all unrelated part hashes, restore prior master exactly and retain both decisions. |
| R26 | 3 | Create, branch, reopen and restore 100 revisions. Inject crashes before and after publication. Zero missing referenced blobs or partially visible revisions. |
| R27 | 13 | Codex, Claude Code, Antigravity and a generic client each drive the same fixture. Identical normalized command outcomes and deterministic master hash. |
| R28 | 13 | Exercise all 18 high-level operations through MCP and CLI with allowed and denied identities. Verify skill discovery per named client or document unsupported status and block that claim. |
| R29 | 3 | Deny every out-of-scope action in the permission matrix, traversal, stale approvals and unsolicited egress. No secret in logs or changes on denial. |
| R30 | 14 | Fresh Windows, macOS and Linux hosts each finish the open fixture offline with no premium tools or model keys. Publish exact OS, architecture and artifact results. |
| R31 | 14 | Clean install, offline verify, upgrade, rollback and uninstall on each OS. Reject tampered dependency and preserve project hashes across all transitions. |
| R32 | 3 | For each foundation schema run positive, negative, unknown field, future version, migration and canonical round-trip fixtures in CI. Zero unexpected outcomes. |
| R33 | 14 | On recorded reference hardware monitor 16 stereo tracks at 48 kHz/256 frames for 30 min with zero underruns and p99 callback <4 ms. Repeat under GPU load and test freeze fallback. |
| R34 | 14 | Map 100% of distributed files to approved terms and notices. Reject unknown, restricted and incompatible fixtures. Require owner sign-off on project licence before release. |
| R35 | 9 | Swap SFZ violin for an authorised premium patch and back. Preserve score hash, report every missing articulation and include zero library bytes in shareable archive. |

Phase 2 passes documentation review when all 35 mappings resolve, the source digest matches, probes are reproducible, limitations and licence holds are explicit, and no production code or assets ship. Owner acceptance is separate.

## Phase 3 measurement record

[Results](../validation/PHASE_3_TEST_RESULTS.md) cover the local foundation rows R02/20/26/29/32. R20 local delivery uses writer commit return to reader callback. R29 covers trusted local capability checks, rejected writes and offline reference execution. Repeat security and latency qualification at each new transport or execution boundary.

## Phase 4 evidence

R03 compares [20 independent notation and performance projections](../validation/R03.json). R07 verifies [100 twice-compiled stress cases](../validation/R07.json) and a separate explicit exhaustion failure. Tests regenerate and compare both reports in memory. See [limits and procedures](../validation/PHASE_4_TEST_RESULTS.md). Symbolic binding qualifies the Phase 4 dry run only. R06 and R35 remain future gates.

## Audio Laboratory planning

The [Phase 5 checklist](../implementation/AUDIO_QUALITY_VALIDATION.md) decomposes R08/09/11 without replacing any threshold. The isolated piano and impulse experiments cannot pass those full gates. Physical loopback and installed plugin evidence must be recorded separately from ordinary CI.

Phase 5 authorization activates [D14](../decisions/README.md) for R08, R09, R11 and the R20, R25–26, R29, R34–35 dependencies. Exact bank, binary, rights, model and device identity constrain every claim. Missing containment, drift, stale state or unvalidated mappings keep the affected [gate](../implementation/AUDIO_QUALITY_VALIDATION.md) open.

The [production test record](../validation/PHASE_5_TEST_RESULTS.md) reports exact observed configurations. R08 passes for the eight offline mappings on the Windows station. R09 has a passing controlled effect matrix and open general-host requirements. R11 remains open until a physical digital pair passes. No criterion was waived.

D15 adds [instrument and software return evidence](../validation/PHASE_5_PLUGIN_MATRIX.md). R08 recall passed again on approved local patches. R09 controlled instruments passed every required OS/format pair plus CLAP. R11 software capture passed its numerical portion. Keep physical digital validation, general host containment and live synchronization open. [Every gate](../validation/PHASE_5_FINAL_QUALIFICATION_REPORT.md) retains its original scope.

D16 approved for development. The [milestones](../implementation/PHASE_6_IMPLEMENTATION_PLAN.md) add fixture details only. All seven Phase 6 gates, the two-minute open cue and outstanding predecessor conditions remain in force.

Under D17 the [Phase 6 results](../validation/PHASE_6_TEST_RESULTS.md) cover R01, R04 synthetic controls, R15 and R19 on the pinned station, R25 and the two-minute integration exercise. The [panel packet](../validation/PHASE_6_MUSICAL_REVIEW.md) does not close R06 or R12. Revalidate Q1–Q8 independently. Keep every original threshold.

D18 adds [proposed B01–B10](../validation/PHASE_6B_ACCEPTANCE_CRITERIA.md) and [T01–T15](../validation/PHASE_6B_BENCHMARK_SPECIFICATION.md) for owner review. The feasibility study qualifies no production gate. Existing rows and thresholds stand.

D19 records [B01–B10 decisions](../validation/PHASE_6B_COMPLETION_REPORT.md) and [T01–T15 evidence](../validation/PHASE_6B_TEST_RESULTS.md) under D18. No inherited threshold is relaxed. Technical print success does not resolve B05, B06, B10, Q1–Q8 or owner release.
