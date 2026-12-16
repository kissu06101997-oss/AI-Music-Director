# Requirements and traceability

R01–R35 reproduce the mandatory coverage headings in order from the prior AI Music Director conversation, “Phase 2 — Master Architecture and Technical Validation”, writing block 82641. R numbers are local identifiers. Each links to the primary Phase 1 passage. The report’s embedded citation tokens are archival, not independently resolvable links. Use the [verification register](../validation/FEASIBILITY_REPORT.md) and [licence review](../licensing/THIRD_PARTY_DEPENDENCIES.md) for evidence.

| ID | Master prompt requirement | Phase 1 | Design | [Decision](../decisions/README.md) | [Gate](ACCEPTANCE_CRITERIA.md) |
|---|---|---|---|---|---|
| R01 | Chief Music Director and agent hierarchy | [L137](../research/PHASE_1_MASTER_RESEARCH.md#L137) | [AGENT_ARCHITECTURE](../architecture/AGENT_ARCHITECTURE.md) | D2 | 6 |
| R02 | Agent orchestration and communication | [L425](../research/PHASE_1_MASTER_RESEARCH.md#L425) | [AGENT_ARCHITECTURE](../architecture/AGENT_ARCHITECTURE.md) | D2 | 3 |
| R03 | Music theory and composition engine | [L211](../research/PHASE_1_MASTER_RESEARCH.md#L211) | [COMPOSITION_ENGINE](../architecture/COMPOSITION_ENGINE.md) | D3 | 4 |
| R04 | Musical style analysis engine | [L137](../research/PHASE_1_MASTER_RESEARCH.md#L137) | [COMPOSITION_ENGINE](../architecture/COMPOSITION_ENGINE.md) | D3 | 6 |
| R05 | Film understanding and cue planning | [L270](../research/PHASE_1_MASTER_RESEARCH.md#L270) | [FILM_ENGINE](../architecture/FILM_ENGINE.md) | D6 | 7 |
| R06 | Instrument performance agents | [L246](../research/PHASE_1_MASTER_RESEARCH.md#L246) | [INSTRUMENT_ENGINE](../architecture/INSTRUMENT_ENGINE.md) | D3 | 6 |
| R07 | Expressive MIDI generation | [L211](../research/PHASE_1_MASTER_RESEARCH.md#L211) | [INSTRUMENT_ENGINE](../architecture/INSTRUMENT_ENGINE.md) | D3 | 4 |
| R08 | Virtual instrument hosting | [L640](../research/PHASE_1_MASTER_RESEARCH.md#L640) | [AUDIO_ENGINE](../architecture/AUDIO_ENGINE.md) | D4 | 5 |
| R09 | VST3, AU and LV2 integration | [L556](../research/PHASE_1_MASTER_RESEARCH.md#L556) | [AUDIO_ENGINE](../architecture/AUDIO_ENGINE.md) | D4 | 5 |
| R10 | DAW automation | [L604](../research/PHASE_1_MASTER_RESEARCH.md#L604) | [AUDIO_ENGINE](../architecture/AUDIO_ENGINE.md) | D4 | 9 |
| R11 | Audio recording and rendering | [L570](../research/PHASE_1_MASTER_RESEARCH.md#L570) | [AUDIO_ENGINE](../architecture/AUDIO_ENGINE.md) | D4 | 5 |
| R12 | Audio analysis and listening capabilities | [L676](../research/PHASE_1_MASTER_RESEARCH.md#L676) | [MIXING_AND_MASTERING](../architecture/MIXING_AND_MASTERING.md) | D5 | 6 |
| R13 | Foley and SFX production | [L270](../research/PHASE_1_MASTER_RESEARCH.md#L270) | [FOLEY_AND_SFX](../architecture/FOLEY_AND_SFX.md) | D6 | 7 |
| R14 | Dialogue production | [L291](../research/PHASE_1_MASTER_RESEARCH.md#L291) | [FOLEY_AND_SFX](../architecture/FOLEY_AND_SFX.md) | D6 | 7 |
| R15 | Mixing and mastering | [L676](../research/PHASE_1_MASTER_RESEARCH.md#L676) | [MIXING_AND_MASTERING](../architecture/MIXING_AND_MASTERING.md) | D5 | 6 |
| R16 | Spatial and immersive audio | [L714](../research/PHASE_1_MASTER_RESEARCH.md#L714) | [DOLBY_ATMOS](../architecture/DOLBY_ATMOS.md) | D7 | 8 |
| R17 | Dolby Atmos integration and licensing | [L750](../research/PHASE_1_MASTER_RESEARCH.md#L750) | [DOLBY_ATMOS](../architecture/DOLBY_ATMOS.md) | D7 | 10 |
| R18 | ADM BWF interoperability | [L714](../research/PHASE_1_MASTER_RESEARCH.md#L714) | [DOLBY_ATMOS](../architecture/DOLBY_ATMOS.md) | D7 | 8 |
| R19 | Professional audio quality control | [L692](../research/PHASE_1_MASTER_RESEARCH.md#L692) | [MIXING_AND_MASTERING](../architecture/MIXING_AND_MASTERING.md) | D5 | 6 |
| R20 | Real-time production event system | [L339](../research/PHASE_1_MASTER_RESEARCH.md#L339) | [SYSTEM_ARCHITECTURE](../architecture/SYSTEM_ARCHITECTURE.md) | D1 | 3 |
| R21 | Web-based DAW interface | [L793](../research/PHASE_1_MASTER_RESEARCH.md#L793) | [WEBSITE_ARCHITECTURE](../architecture/WEBSITE_ARCHITECTURE.md) | D8 | 11 |
| R22 | Interactive 3D virtual studio | [L835](../research/PHASE_1_MASTER_RESEARCH.md#L835) | [THREE_D_STUDIO](../architecture/THREE_D_STUDIO.md) | D8 | 12 |
| R23 | Agent activity visualization | [L879](../research/PHASE_1_MASTER_RESEARCH.md#L879) | [THREE_D_STUDIO](../architecture/THREE_D_STUDIO.md) | D8 | 12 |
| R24 | Instrument performance visualization | [L879](../research/PHASE_1_MASTER_RESEARCH.md#L879) | [THREE_D_STUDIO](../architecture/THREE_D_STUDIO.md) | D8 | 12 |
| R25 | Human approval and feedback workflows | [L899](../research/PHASE_1_MASTER_RESEARCH.md#L899) | [STUDIO_ARCHITECTURE](../architecture/STUDIO_ARCHITECTURE.md) | D1 | 6 |
| R26 | Project persistence and version control | [L1106](../research/PHASE_1_MASTER_RESEARCH.md#L1106) | [SYSTEM_ARCHITECTURE](../architecture/SYSTEM_ARCHITECTURE.md) | D1 | 3 |
| R27 | External AI agent integration | [L460](../research/PHASE_1_MASTER_RESEARCH.md#L460) | [MCP_ARCHITECTURE](../architecture/MCP_ARCHITECTURE.md) | D9 | 13 |
| R28 | MCP server and agent skills | [L460](../research/PHASE_1_MASTER_RESEARCH.md#L460) | [MCP_ARCHITECTURE](../architecture/MCP_ARCHITECTURE.md) | D9 | 13 |
| R29 | Security and privacy | [L1065](../research/PHASE_1_MASTER_RESEARCH.md#L1065) | [SECURITY_ARCHITECTURE](../architecture/SECURITY_ARCHITECTURE.md) | D9 | 3 |
| R30 | Cross-platform compatibility | [L1134](../research/PHASE_1_MASTER_RESEARCH.md#L1134) | [SYSTEM_ARCHITECTURE](../architecture/SYSTEM_ARCHITECTURE.md) | D10 | 14 |
| R31 | Installation and dependency management | [L1153](../research/PHASE_1_MASTER_RESEARCH.md#L1153) | [SYSTEM_ARCHITECTURE](../architecture/SYSTEM_ARCHITECTURE.md) | D10 | 14 |
| R32 | Automated testing | [L1195](../research/PHASE_1_MASTER_RESEARCH.md#L1195) | [MASTER_BLUEPRINT](../architecture/MASTER_BLUEPRINT.md) | D10 | 3 |
| R33 | Performance optimization | [L1153](../research/PHASE_1_MASTER_RESEARCH.md#L1153) | [AUDIO_ENGINE](../architecture/AUDIO_ENGINE.md) | D4 | 14 |
| R34 | Open-source licensing | [L1043](../research/PHASE_1_MASTER_RESEARCH.md#L1043) | [SECURITY_ARCHITECTURE](../architecture/SECURITY_ARCHITECTURE.md) | D10 | 14 |
| R35 | Commercial instrument compatibility | [L624](../research/PHASE_1_MASTER_RESEARCH.md#L624) | [INSTRUMENT_ENGINE](../architecture/INSTRUMENT_ENGINE.md) | D3 | 9 |

## Additional constraints in the two briefs

- Local install and opt-in servers expand Phase 1 lines 61–74 under R29–31. Listening and restoration extend lines 270–293 and 676–713 under R12/14.
- Professional production covers original BGM, OST, recording and user-editable sessions under R03–15 and R25. Indian, Western, electronic and regional packs are part of R06–08/35. A free path and optional paid route are both required.
- Authentic website activity and spatial interactivity bind R16/20–24. Official monitoring, encoding and delivery each require separate evidence under R17.
- Provenance, disclosure, originality and sample restrictions bind R04/19/26/34. No detector claims. Reusable host skills and APIs bind R27–29.
- Phase 2 instructions 1–3 and Git workflow are audited in the completion report. Instructions 4–6 and 8–9 map to feasibility, stack, risks and licensing. Instructions 7 and 10–12 map to this matrix and the ADRs. The deliverable tree and development rules are reviewed before handoff. No production authorisation follows from Phase 1’s implementation suggestions.

## Phase 3 evidence

R02, R20, R26, R29 and R32 retain their original gates. [D11](../decisions/README.md) refines the implementation and the [test record](../validation/PHASE_3_TEST_RESULTS.md) maps results to those gates. See the [checklist](../implementation/PHASE_3_IMPLEMENTATION_PLAN.md) for supporting work toward later gates.

## Phase 4 evidence

R03 and R07 use [D12](../decisions/README.md) and [measured evidence](../validation/PHASE_4_TEST_RESULTS.md). R05 retains absolute clocks. R06 receives symbolic contracts only. R20/25/26 cover events and scoped revision recovery. R29 adds bounded local import paths. R30–32 retain the six CI jobs and dependency lock. R34 remains pending owner licensing. R35 receives only a dry binding test. Later requirements and deadlines remain unchanged.

## Phase 5 requirements and evidence

D13 proposes [R08/09/11 gates](../implementation/AUDIO_QUALITY_VALIDATION.md), informed by R03/07 and R06/35. Preserve R20 and R25–29 for actual state, approvals, revision integrity, host neutrality and permissions. R22–24 are contract dependencies only. R30–34 guide packaging, test, resource and rights evidence. R10, R12–19, R21 and the remaining creative and production requirements keep their existing roadmap deadlines.

Phase 5 authorization activates [D14](../decisions/README.md) for R08, R09, R11 and the R20, R25–26, R29, R34–35 dependencies. Exact bank, binary, rights, model and device identity constrain every claim. Missing containment, drift, stale state or unvalidated mappings keep the affected [gate](../implementation/AUDIO_QUALITY_VALIDATION.md) open.

| Requirement | Implemented trace | Open dependency |
|---|---|---|
| Instruments (R08 and R35) | [Recall](../validation/R08.json), [acoustics](../architecture/PHASE_5_ACOUSTICS.md), [binding and revision](../validation/PHASE_5_REVISION.json) | Player review, extended maps and plugin instruments |
| Hosts (R09 and R29) | [Isolated fixture results](../validation/R09.json) and [operator restrictions](../implementation/PHASE_5_AUDIO_LAB.md) | Native denial sandbox, external instrument qualification |
| Rendering (R11 and R33) | [Audio](../validation/PHASE_5_AUDIO.json), [resource trials](../validation/PHASE_5_BENCHMARK.json), [device status](../validation/R11.json) | Physical digital pair, streaming and release backend selection |
| State and evidence (R20, R22–26 and R34) | [Twin](../validation/PHASE_5_TWIN.json), [manifest](../validation/PHASE_5_OUTPUTS.json), [licensing](../licensing/PHASE_5_PRODUCTION_REVIEW.md) | Live and visible skew, release rights, distribution packaging |

### D15 qualification update

R08 and R35 retain editable, score-preserving mappings for all eight patches. R09 and R29 require scoped instrument identity, independent control checks and recovery. R11 and R33 distinguish process loopback, actual device timing and offline performance. R20, R22–26 and R34 retain the applied-state, event, revision and provenance boundaries. See the [gate ledger](../validation/PHASE_5_FINAL_QUALIFICATION_REPORT.md).

D16 approved for offline development. Trace R01/04/06/12/15/19/25 through the [Phase 6 assessment](../validation/PHASE_6_DEPENDENCY_ASSESSMENT.md) to [M0–M7](../implementation/PHASE_6_IMPLEMENTATION_PLAN.md). R08/09/11 remain governed by the [open register](../validation/PHASE_5_OUTSTANDING_QUALIFICATION.md). Preserve R20/26–29/34 and D1–15.

D17 implements R01/02/04 with host proposals, role receipts and source dispositions. R06/07/08 use [registered players](../implementation/PHASE_6_MUSIC_DIRECTOR.md) and qualified private bindings. R12/15/19/25 require measured review, editable stems, candidate QC and rollback. R20/26/29/34 retain replay, grants and provenance. R06/R12 human requirements and Q1–Q8 remain mandatory.

D18 research extension maps R01–04 and R06–08 to evidence, planning, player and performance contracts, R12/15/19/25 to listening and selective revisions, R20/22–24 to genuine applied state and R26–35 to operational controls. [Design](../architecture/PHASE_6B_ARCHITECTURE.md). All existing IDs and later-phase responsibilities remain in force.

D19 applies D18 to private R01–04 planning, R06–08 technique and timing, R12/15/19 preliminary audio, R20/24/25 applied replay and revisions, R26/29/34 publication control and R30–35 resource evidence. Preserve the full [catalogue matrix](../validation/PHASE_6B_INSTRUMENTS.json) and outstanding obligations.
