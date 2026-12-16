# Phase 6 implementation plan | proposed

No execution authority. Require explicit approval of D16 and this offline scope. Keep the original [gates](../planning/ACCEPTANCE_CRITERIA.md) unchanged. See [dependencies](../validation/PHASE_6_DEPENDENCY_ASSESSMENT.md) and [research](../research/PHASE_6_READINESS_RESEARCH.md).

## Sequence and evidence

| Milestone | Inputs and implementation | Required demonstration |
|---|---|---|
| M0 Baseline | Verify approved revision, clean tree, lock, decisions, grants and exact renderer inventory. Preserve previous sessions and evidence | Fresh regressions, offline CLI smoke test and denied export with zero files. Unqualified stations run symbolic tests and explicitly block audio |
| M1 R01/02 | Build typed brief, plans, assignments, findings, decisions and scoped diffs. Route rules and host proposals through one command service and durable leases | Account for all 21 roles on one brief including justified skips, input/output/reviewer for active roles. Replay 100 duplicates, kill one worker, reject a cycle, zero duplicate publications |
| M2 R04 | Authorized descriptors, source ledger, seeded motifs and variation, reference fingerprint comparison and disposition | Before rendering catch 10/10 transposed eight-note quotations, ≤2 flags in 20 unrelated controls. Require reviewer disposition and permission. Deny unresolved matches |
| M3 R06/07 | Score two alternative plans, implement profile-aware voice leading, phrase and cycle constraints, player budgets and curve compiler | Positive and negative fixtures for each selected profile and technique. All 100 R07 cases twice, explicit exhaustion. Two qualified players per tradition rate ten phrases each with median ≥4/5 on idiom and playability, no impossible gestures. Include tala, bols, meend, gamaka, bow and breath. Human gate remains open without panel |
| M4 R12 | Approved dry stems, analysis windows, clips and review queue | Seed three each of clipping, silence, inversion and offset. Locate all 12 within one predeclared window. Two engineers review level-matched blind comparisons and log timed findings |
| M5 R15 | Persist eight-track graph, sidechain, grouped buses, pre/post sends, automation, latency and returns. Reject graph cycles | Reopen and reprint. Linear pre-master residual below −90 dBFS peak. Broadcast fixture −23 ±0.5 LUFS and ≤−1 dBTP. Preserve unity and separate nonlinear print |
| M6 R19 | Profile-specific mastering, rights and metadata checks, conversion, independent readback, evidence-bound export | Pass every selected published meter vector within its tolerance. Corrupt one fixture per hard rule. Zero successful exports after hard failures. Missing reference set leaves gate unverified |
| M7 R25 | Integrate one original two-minute open cue, expose bounded human feedback and incremental rendering | At 48 kHz verify 5,760,000 programme frames with declared separate tail. Edit cello bars 17–24, reject stale consent, preserve unrelated part and independent stem hashes, recompute affected buses and master, restore previous master exactly and retain both decisions |

M1 precedes M2 and M3. Freeze plans before M4. M5 consumes aligned prints. M6 requires calibrated analysis and M5. M7 requires the integrated path. Missing reviewers allow further offline engineering only. No gate passes by skip.

## Contracts and controls

Use versioned studio commands with request ID, actor from authenticated context, project, base revision, dependency digests, scope, seed, limits and expected outputs. Add a plan proposal such as a 120-second brief with a locked cadence and a request for two alternate motif contours. Return candidate digests and differences. Acceptance requires a separate authorized action bound to the exact inputs. Reject stale revision, unknown fields, unsupported versions and out-of-scope parts. Existing projects reopen without fabricated plans. Add explicit migrations before writing new schemas.

Start with local rules and CLI requests. Make optional model providers inert by default. Budget two transient retries maximum, never repeat ambiguous side effects, cap creative iteration and record stop reason. Cache by input, seed, engine, patch, parameters and policy version. Revalidate rights on cache hits. Test revocation, prompt injection, path escape, denied egress, cancellation, stale workers and partial writes. Never place secrets or private reasoning in events.

Run the locked checks from [CONTRIBUTING](../../CONTRIBUTING.md) and [foundation](CORE_INFRASTRUCTURE.md). Preserve 20 R03 round trips, R07, R08 recall, R09 trusted labs, R11 evidence, mute, interruption and twin replay. Run all six OS/Python jobs. Separate CI, local bank, human and physical results. Save per-gate JSON with inputs, versions, digests, seed, platform, measured values, limits, reviewer and status. Keep large media local. Publish a completion report, listening packet, limitations and rollback instructions before owner review.
