# Proposed versioned instrument contracts

Design only. The following objects are not registered in the 0.4.0 validator. Add separate strict definitions under approval. Resolve existing instrument/1.0, plugin/1.0, tradition/1.0, scoreIR/1.0, job/1.0, asset/1.0, rights/1.0, provenance/1.0, render/1.0 and event/1.0 by digest or stable ID. Do not duplicate their values as mutable facts. Where a capability is unknown, record unknown and block a required feature. Never infer support from file extension.

| Proposed record | Required fields and validation |
|---|---|
| instrumentBinding/1.0 | binding ID, semantic instrument ref, family, tradition ref, part ID, backend ref, patch ref, optional rig ref, rights refs, grant scope, fallback policy. Resolve the part in the exact score revision |
| backendProbe/1.0 | backend ID, external/library/plugin kind, binary digest, vendor class ID, plugin ref if applicable, OS, architecture, build, driver, tested rates/layouts, offline status, realtime-only flag, block constraints, latency and tail frames by rate, cold load, peak RSS, streaming and CPU budgets, evidence and date |
| patchMap/1.0 | patch ID, dependencies and preset/state digests, bank/program when known, sounding MIDI range inclusive, max voices including sustain, named articulation triggers with lead frames, exclusivity, release and reset, velocity regions and sequence state, CC bindings, bend range cents, precision, channel or per-note scope, tuning reference, physical parameters and plugin parameter IDs, units, min/max/default, automation granularity |
| rigMap/1.0 | model and texture asset refs, version, units, local axes, joint or morph IDs, semantic controls, piecewise value mapping with limits, contact and release rules, optional quality tiers. Reject unknown target IDs. No executable asset scripts |
| instrumentState/1.0 | instance and binding hash, revision, transport epoch, sample frame, active note IDs and voice assignments, key-down versus pedal-held state, controllers, bends, technique, parameter values, preset, sequence counters, applied sequence and fidelity flags |
| performanceBatch/1.0 | score and performance hashes, instance, sample rate, epoch, first frame, ordered actions with frame offset, ordinal, source note/agent/job and outcome. Link to event envelope, never invent agent IDs |
| renderReceipt/1.0 | render and job refs, backend and graph hashes, timing map, start, intended end, tail, dropout count, stem and QC refs, provenance, rights decisions, reproducibility class and invalidation reasons |

Persistent sample positions use decimal strings. Transient offsets are nonnegative integers within a block. Layout is an ordered speaker list or explicit object mapping, never a channel count alone. Parameter IDs must remain stable across reopen. Reject stale state by binary hash. Range and velocity limits intersect definition, profile and patch. Overlapping layers require named crossfade or round-robin behavior. Reject coverage gaps in a requested range. Unsupported policy values are block, approved alternative binding or labelled preview only. A fallback needs a new approval and receipt.

## Worked contract test

For a proposed cello instance bind the Phase 4 cello part to a manifest whose action map has normal only. Compile bars 17–24 with accent. Expect missing accent before dispatch, no keyswitch guessing, no change in score digest. Bind a second cleared manifest with accent and measured switch lead. Schedule the switch in preroll and retain the score hash. Check missing preset, expired rights, 17 simultaneous independent bends and stale rig ID separately. A missing rig disables that visual path. Invalid sound capabilities prevent the affected stem.

Test each new definition with positive, missing-field, unknown-field, future-version, upgrade and canonical encoding fixtures. Snapshot old contracts before migration. Schema additions must preserve Phase 3 replay and Phase 4 R03/R07 results.
