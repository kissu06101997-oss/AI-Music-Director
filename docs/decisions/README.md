# Architecture decision records

Proposed for owner review on 2026-12-16. Each record states the pressure, selected option, rejected alternative and consequence. Supersede by a linked new record when the listed evidence changes. [Requirements](../planning/REQUIREMENTS.md) map decisions to gates.

| ID | Context and recommendation | Alternative and trade-off | Revisit trigger |
|---|---|---|---|
| D1 | Scoped edits need one authoritative local writer, immutable blobs and transactional outbox | Flat project files simplify inspection but risk partial multi-file commits. Snapshot export adds work | R20/26 fail or simultaneous editors need independent writers |
| D2 | Use typed job DAG and creative role contracts for bounded autonomy | Free-form agent chat obscures retries and authority. Schemas need migrations | R01/02 expose missing collaboration semantics |
| D3 | Preserve symbolic score and tradition-aware gestures independently of patches | MIDI-only loses intent. Two projections need loss reports | R03/06/07/35 show an unrepresentable technique |
| D4 | External open renderer first, isolated native C++ graph later | DAW-only ties execution to sessions. Direct JUCE adoption adds licensing decisions. Native adapters cost more QA | R08–11 or R33 miss latency or compatibility |
| D5 | Editable graph and named mastering profiles with measured and human review | Single waveform normalization cannot preserve mix intent. Requires reference meters and listeners | R12/15/19 fail against delivery spec |
| D6 | Source timestamps, rational mapping and per-reel checkpoints | Rounded frame increments drift. Absolute mapping needs conform and proxy indexes | R05/13/14 fail on real footage |
| D7 | Neutral scene with open exports and isolated licensed bridge | Vendor-only master blocks open users. Translation may lose metadata | R16–18 reveal unsupported mappings |
| D8 | Two projections of one native transport | Independent browser engine duplicates state. Requires latency correction and event recovery | R21–24 show persistent skew |
| D9 | Shared command policy behind MCP, CLI and HTTP | Per-host scripts fragment behaviour. Version negotiation and adapter tests required | R27–29 expose capability gaps |
| D10 | Monorepo, per-platform manifests, optional proprietary installs and deferred project licence | Bundled turnkey stack simplifies setup but complicates redistribution. Offline installation needs verified packs | R30–34 or owner licence decision changes boundaries |

## D11 | Phase 3 local durability and replay

Implemented under D1/D2/D9/D10. R02/20/26/29/32 need real publication recovery before native audio. The Windows CI reader exceeded the latency gate with the rollback journal. Select SQLite WAL for new local projects, FULL synchronization and an online backup under a writer lock. Raw index copies can omit committed WAL frames. Require hard links for exclusive first publication. This narrows filesystem support and requires backup tests. Keep canonical JSON snapshots in SQLite with immutable hashed media and artifact blobs. Choose one worker slot and explicit queue runs over a daemon to avoid claiming unattended recovery. Narrow player edits by base and artifact and bind retry keys to actor and content. Revisit when testing multi-writer workflows, measured storage overhead, remote grants or native processes. See [evidence](../validation/PHASE_3_TEST_RESULTS.md).

## D12 | Symbolic interchange and controller safety

Phase 4 implements D3 without rewriting existing score/1.0 artifacts. Select a strict scoreIR/1.0 under music, with a deterministic legacy migration on read. Plain MusicXML and SMF files require a loss report. Embedding a private score dump would hide interoperability failures. The trade-off is that restoration of nonprojected fields requires the project. R03 therefore compares separate oracles and whole-document recovery.

For R07 allocate channels per part for the full file and per live note through pedal release. This avoids ambiguous cross-track reuse and sacrifices density. Reject exhaustion explicitly. Reassess after R06 musician review or negotiated MIDI 2.0 capabilities. Keep R35 mock mappings outside canonical snapshots. No audio worker changes.

## D13 | Proposed Phase 5 execution and twin boundary

Retain D1–D12. Prefer an external FluidSynth reference and separate C++20 graph worker with a miniaudio device trial, PortAudio comparator and format-specific adapters. A DAW-only solution would constrain portability, JUCE linking awaits licence review and SMF timing alone misses the one-frame impulse target. Add an absolute rational-to-sample plan, genuine applied-event stream and independent visual consumer. Preserve per-binding limitations and test exact tuples. Costs are extra adapters, clock calibration and platform qualification. Revisit on failed isolation, timing, licensing or loopback evidence. This record awaits production approval.

## D14 | R08/09/11 scoped laboratory

Activate D13 under the production authorization. Use exact reviewed local assets and self-built C++20 binaries. Prefer a small original PCM zone player, subtractive synth and instrument-specific modal models while sfizz, Surge and specialist instruments remain unqualified. Trade limited coverage for reproducible native frame execution without adding a runtime library. Reject arbitrary external code and missing mappings. Keep controller state and rendering separate. Gate additional host and device tuples independently. Require level, pitch, recall, loopback and musician evidence before broader claims. Preserve all commercial and spatial options.

## D15 | R08/09/11 evidence boundaries

Keep R08 changes in the versioned playback plan. Zone corrections leave the score and source WAVs intact. Existing notes remain valid. Rebuild bindings for the current engine and retain previous prints for comparison. For example a tabla stroke with bol Ge can have a CC1 pressure curve. Reject unknown bols and absent actions before dispatch. Never silently reinterpret an old receipt.

For R09 use reviewed original DSP behind pinned, disposable adapters plus the system DLS instrument. This limits compatibility but lets the lab measure actual chord output and recover state without importing unknown code. Refuse external paths until native containment is tested. For R11 choose process-only WASAPI to avoid capturing unrelated audio. Report physical latency and driver counters separately. Use process CPU accounting on Windows. See [qualification and remaining gates](../validation/PHASE_5_FINAL_QUALIFICATION_REPORT.md) and [source terms](../licensing/PHASE_5_QUALIFICATION.md).

## D16 | Conditional Offline Progression — approved by owner

The roadmap requires Phase 5 before Director and mix. Owner authorized M0–M7 from 997ebca. Permit overlapping offline development while keeping Phase 5 open. The [dependency assessment](../validation/PHASE_6_DEPENDENCY_ASSESSMENT.md) shows which jobs consume stored data. Retain every [qualification obligation](../validation/PHASE_5_OUTSTANDING_QUALIFICATION.md) and require closure of applicable predecessor gates before phase exit and production release. Sequential execution remains the default and reduces rework. Overlap risks stale bindings and repeated QA. Pin dependencies, revalidate changed backends, stop affected jobs on scope expansion or failed regression and revert to sequential work if isolation fails. No new dependency or licence decision.

## D17 | Offline Director, performance and stereo candidates

Under D16, bind host-selected choices to immutable proposals, deterministic dependent jobs, reviewed patches and a limited feed-forward mix. Keep symbolic intent, instrument bindings, acoustic receipts and delivery decisions separate. This reuses the existing scheduler and score while limiting composition to explicit profiles and the mix to reviewed stereo processing. An unconstrained text or plugin execution path would lose reproducibility and grant isolation. Deny stale inputs, unsupported gestures, changed tools, uncertain reference permissions and unreviewed publication. Preserve the prior revision on failure.

R01/02/04/06/07/08/12/15/19/25/29/34 use the [operator guide](../implementation/PHASE_6_MUSIC_DIRECTOR.md), [measured evidence](../validation/PHASE_6_TEST_RESULTS.md) and [carried-forward terms](../licensing/PHASE_6_DEPENDENCIES.md). Recheck affected metrics after any binding or calibration change. No change to project licence or Phase 5 prerequisites.

## D18 | Owner approved offline Phase 6B implementation

Authorization from 262a73c activates M0–M10 under D16 and D17. Retain every predecessor gate. History follows.

The owner authorized an extension of Phase 6 for research, architecture, planning and small isolated probes from 71e88b7. No production authorization. Propose preserving Score IR and the existing job, review and event boundaries, using separately versioned style, seat and contact records, and grouped offline renders. This avoids per-tradition score forks and generic patch substitution, at the cost of more dependency tracking, source clearance and validation. Compare grouped versus direct prints before scaling. Reject uncertain rights, unavailable contacts and unauthorized execution. Keep D16/D17, R01–35 and Q1–Q8. See [architecture](../architecture/PHASE_6B_ARCHITECTURE.md), [terms](../licensing/PHASE_6B_DEPENDENCIES_AND_ASSETS.md) and [decision](../validation/PHASE_6B_READINESS_REPORT.md). Owner approval is required before adopting the proposed implementation and gates.

### D19 | Private cinematic prints and section recovery

Under D18 keep one Score IR, seat-specific rational contacts, approved offline data and separate versioned project receipts. Reuse unchanged dry stems by digest and recalculate dependent family buses, returns and preliminary master. A broader cache would require proof of downstream equivalence. The generic archive omits nested blobs and cannot establish cinema rights, so deny it for projects with cinema history. Keep complete local sessions. [Scope and verification](../implementation/PHASE_6B_CINEMATIC_STUDIO.md). No changes to D16 containment, distribution authority or later phase gates.
