# Phase 6B architecture | proposed D18

Preserve [D16 and D17](../decisions/README.md), the [system transaction](SYSTEM_ARCHITECTURE.md) and [Phase 1](../research/PHASE_1_MASTER_RESEARCH.md) split between intelligence, production engine, adapters and experience. This is a change design. No production schema or interface is activated.

## Dependency matrix

| Stage | Reuse and current limitation | Proposed extension and rejection boundary |
|---|---|---|
| Brief and evidence | [Director](../../src/studio/director.py) validates brief/1.0, keyword interpretation, four mood positions and 4–64 bars. [Style](../../src/studio/style.py) accepts short monophonic observations | [Evidence-backed profiles](ADVANCED_STYLE_PROFILE_ARCHITECTURE.md) and narrative spans. Never mutate a saved prompt or infer licence. Reject an unresolved required locality |
| Composer | [Arranger](../../src/studio/arranger.py) builds four-bar cells, triads, drones and seeded responses. It assumes four quarters | Add a section graph and cycle-to-meter mapper using Score IR bar boundaries. Preserve rational tempo changes and stable note IDs. No undocumented pitch or bar flattening |
| Seats | [Commission](../../src/studio/commission.py) currently keys by instrument name, uses per-player tasks and common checks. [Players](../../src/studio/players.py) has eight strategies | Separate section, seat and patch identities. Key state by instance. Registry admission requires measured caps and permissions. [Supervisors](VIRTUAL_MUSICIAN_EXPANSION.md) add data scopes, no broader grants |
| Contacts | [Score IR](../implementation/SCORE_IR.md) carries timing, onset, melody, phrase, swara, bol and control points with strict validation | Use companion contact records for stick, pressure, language, body and physical state. Reject unsupported execution. Keep notation and MIDI losses explicit |
| Rendering | [Audio service](../../src/studio/audio_service.py) caps direct plans at 32 parts. Existing patch IDs and rights match exact instruments. [Console](../../src/studio/console.py) accepts eight dry sources | Stage verified groups of ≤8, freeze with provenance, validated submix inputs and top-level shared buses. Do not flatten canonical parts or silently truncate larger scores |
| QA and feedback | [Comparison](../../src/studio/critique.py) assumes four beats per bar, feedback changes dynamics and technique with a four-edit limit | Use actual meter boundaries. Add region, role and layer locks, closure over shared tails and approval invalidation. Reuse versioned decisions and review gate |
| Presentation | [Applied-state model](ACOUSTIC_DIGITAL_TWIN_EXPANSION.md) and job outbox | Readonly subscribers to authenticated snapshots. No interpolation of fictional work. No browser dependency for sound |

## New records and invariants

All prospective records have exact schema/version, revision, actor from service, sorted dependency digests, request key, root project, input and output scopes, policy version, seed and resource budget. Validate finite quantities, bounded counts, monotonic offsets and foreign keys. Store immutable side artifacts through the existing controller. No arbitrary project code or untyped extension bags.

- arrangementPlan links style, tempo and meter digests to a directed acyclic section graph. Each span has a half-open beat interval, dramatic function, chord or modal constraint, motif source, transformation, density range and stop/tail policy. Unroll finite repeats before leasing.
- ensembleSeat identifies stable part, player ID, instrument variant, section, permitted gestures, range override that can only narrow, role, performer count and binding digest. Map sounding to written transposition once. Instrument names no longer identify files.
- performanceContact identifies note, seat, absolute rational intent, bounded time offset, effector, target zone, implement, preparation, contact, damping, release and pressure curve. Map pressure to a calibrated or explicitly relative domain. A physical constraint violation yields a structured refusal, never a silent generic note.
- sectionPrint contains source stem and sidechain hashes, common frame origin, latency compensation, channel layout, pre/post sends, automation, processing history, tail, freeze state and bus files. reviewFinding binds the evidence, measured range, severity and recheck rule. Reuse the existing approval record.
- Read version 1 projects without creating inferred contacts. New companions are optional on old projects. For commissioned 6B work require all referenced companions before publishing. Use migrations on copies, check unchanged semantic hashes, reject future versions and dangling IDs. Rollback by restoring the old immutable snapshot with fresh review scope.

## Worked dependency example

Changing a pickup on seat Frame02 in T01 keeps the other players' score and dry hashes intact. Recompile the affected contact with a look-behind for an already ringing membrane and a look-ahead to the next verified state checkpoint. If sequence or resonance state fails to converge, reprint the entire instrument. Rebuild the percussion group, shared room, any bus keyed by that signal, premaster, delivery, analysis, manifest and linked review. Never claim adjacent master bytes are unchanged under global dynamics. Invalidate consent even on identical content under a new head. Reject the edit if any affected musical event intersects another player's lock.

## Scale without bypassing limits

The existing Director limits a request graph to 32 jobs. Plan one bounded graph per section with parent receipts and barriers, cycle-check the whole graph before splitting. No cross-section side effects until aggregate publication. Keep one reference clock. Preserve independent PCM or float buses through intermediate renders. Freeze dry trigger and send feeds upstream, sum once, apply shared ducking and room only in their owning graph. Compare a small flattened control against the grouped print, then null the linear final components. Nonlinear stages get separate readback.

Sample caches require current source, bank, engine, rate, channel layout, patch, policy, score and contact hashes plus previous state and seed. A cache hit still rechecks permissions. Independent creative alternatives have separate keys. Timeout, cancellation or unknown output status retains the prior snapshot and marks only proven completed work reusable. Streamed content, remote providers and arbitrary plugins remain blocked pending separate qualification.

## Boundary with later phases

Allow note-triggered kick, sub, pulse, tonal drone, filtered noise and anchored musical transitions. Reversals require authorized sources and preroll. Distorted texture needs bounded oversampling and peak tests. Leave picture spotting, Foley, dialogue, asset search for scene effects and long-reel conform to Phase 7. Preserve professional DAW exchange, mastering, immersive scene data, optional licensed Atmos, web DAW and visual state paths. No later delivery claims.
