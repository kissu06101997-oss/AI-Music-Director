# Research gaps and release risks

Likelihood and impact are engineering estimates. H = high, M = medium. Owners are proposed functions. Close only with linked artifacts and reviewer sign-off.

| Gap | Likelihood / impact | Owner and investigation | Failure response and gate |
|---|---|---|---|
| Branch, undo and crash consistency | M/H | storage, inject process loss and disk exhaustion around blob publication | recover prior snapshot, block P3 R26 |
| External host disclosure or excess grants | M/H | security, inspect offline traffic and test revoked grants and malicious project text | disable remote path, R29 |
| Cultural accuracy and expressive pitch | H/H | music lead, recruit Indian and Western specialists, validate packs and bends | narrow advertised techniques, R06/07 |
| Reference overlap misses | H/H | music editor, blind short motifs and transformations | manual review before release, R04 |
| No approved free instrument bank | H/H | rights lead, document separate SF2 and SFZ permissions and commercial stem uses | create original cleared fixtures, block open audio proof R08/34 |
| Crash, drift or nondeterminism in host | H/H | audio lead, soak and restore per plugin hash | quarantine or freeze, R09/11/33 |
| Monitoring latency and proxy drift | M/H | film lead, measure physical loopback and VFR conform | recalibrate or reconform manually, R05/11 |
| Meter and restoration quality | M/H | mix lead, obtain reference vectors, qualified ears and target specs | withhold master, R12/14/19 |
| Unsupported ADM profile or Dolby routing | H/H | spatial lead, independent readback and authorised vendor test | offer verified layout only, R16–18 |
| Browser backlog or misleading action | M/H | UI lead, disconnect and overload transport and GPU | reset from snapshot or disable 3D, R20–24 |
| Host protocol and quota changes | H/M | integrations, run named host matrix at pinned versions | expose CLI, pause model work, R27/28 |
| Transitive terms, SDK or sample restrictions | H/H | release lead, SBOM and counsel review per distribution | exclude component, R34/35 |
| Installer readiness and optional server isolation | M/H | platform lead, restore and cross-project denial drills | limit support to verified local builds, R29–31 |

## D11 follow-up

R02/20/26/29/32 local regression checks pass. Storage lead must test sustained WAL growth, orphan cleanup, hard-link availability and backup throughput before large sessions. Execution lead must measure deadlines and establish OS isolation before untrusted workers. Security lead must revalidate remote grants and egress before networking. If any boundary fails, keep it disabled and retain the trusted local workflow.

## D12 follow-up

- R03 interchange lead, medium likelihood and high impact. Third-party application behavior and hostile file handling remain unqualified. Keep reports and canonical snapshots. Validate additional editors and fuzz bounded parsers before public ingestion.
- R07 performance lead, high likelihood of exhaustion in dense scores. Stop on unsafe allocation. Future routing or multiple ports need a separate test matrix.
- R06/35 music lead, high impact. Expert musicians must review vocabulary, bends, playing constraints and real patch mapping before claims about idiomatic sound.
- R20/26/29 storage lead, medium impact. Output publication and event commit cannot be atomic across two stores. Reconcile exported digests before retry after interruption. Keep the trusted local owner boundary.

## D13 readiness risks

| Risk | Likelihood / impact | Owner, mitigation and exit |
|---|---|---|
| Quantized SMF and backend block latency | H/H | Audio lead. Retain absolute frames and measure applied offsets before R11 claims |
| Native crash, licensing prompts or network egress | H/H | Security lead. Fail closed on unsupported containment. Demonstrate R09 fault matrix and R29 denials |
| Missing tabla/veena assets or unauthentic mapping | H/H | Music and rights leads. Clear exact content and obtain specialist review. Never rename substitutes to satisfy R08 |
| Missing device or licensed host on CI | H/H | Lab owner. Dedicated OS and digital loopback sessions, leave unsupported rows unverified |
| Tail truncation and nondeterministic recall | M/H | DSP lead. Bounded drain, pinned state and freeze. Verify R11 and independent stems |
| GPU backlog or stale seek | M/H | Experience lead. Epoch and replay checks, disable visuals without affecting sound. R24 later |
| Memory pressure and streamed underflow | H/H | Platform lead. Cold cache tests and admission control before parallel prints. R33 later |

Phase 5 authorization activates [D14](../decisions/README.md) for R08, R09, R11 and the R20, R25–26, R29, R34–35 dependencies. Exact bank, binary, rights, model and device identity constrain every claim. Missing containment, drift, stale state or unvalidated mappings keep the affected [gate](../implementation/AUDIO_QUALITY_VALIDATION.md) open.

Observed in Phase 5. A quiet D cello layer and a slow synth attack missed initial thresholds. Retain the first-window checks after every bank change. Windows exposed only microphone inputs, so the device gate remains open. The controlled plugin lab cannot establish native containment of unknown code. Keep arbitrary plugins disabled. See [evidence](../validation/PHASE_5_TEST_RESULTS.md).

D15 | R08 tuning estimates depend on pitch, vibrato and source decay. Screen independent takes and obtain musician evidence before advancing fidelity levels. R09 recovery cannot prevent a worker accessing unrelated resources. Block unknown modules until native denial tests pass. R11 process timestamps can hide physical drift or driver losses. Require a clocked digital return. R33 offline blocks cannot predict live scheduling. [Observed limits and owners](../validation/PHASE_5_FINAL_QUALIFICATION_REPORT.md).

D16 approved overlap, sequencing risk. R01/04/06/12/15/19/25 could inherit stale audio evidence, untrusted research or unjustified listening claims. Engineering must pin bindings, reject unauthorized content, rerun changed paths and retain human decisions. Block release on missing evidence. See [Q1–Q8](../validation/PHASE_5_OUTSTANDING_QUALIFICATION.md).

D17 | R01/04 role labels may overstate reasoning and narrow reference checks may miss quotations. Record executor type and require source-specific permission and disposition. R06/12 profile errors, modelled ornaments and blind-order disclosure can bias ratings. The coordinator keeps the private key and obtains independent timed assessments. R15/19 software or asset changes invalidate meter and null evidence. Requalify before use. R25/29/34 stale approval or a privileged CLI exposed to a remote host can permit unintended disclosure. Use authenticated grants and exact revision scopes. Engineering owns the [checks](../validation/PHASE_6_TEST_RESULTS.md), the owner controls release.

D18 | A proxy can misrepresent regional practice, translated names can conflate distinct traditions, and a subgroup freeze can duplicate sidechains or reuse revoked media. Practitioner review and per-source clearance belong to the music and rights leads. Engineering must preserve distinct seat identities, count each trigger once, invalidate dependent caches and compare nulls. Keep unsupported features blocked under [B01–B10](../validation/PHASE_6B_ACCEPTANCE_CRITERIA.md).

D19 | R06/08/12 unreliable fundamental detection, sparse velocity layers and shared excitation models can overstate fidelity. The music lead requires matched takes and independent assessment. R20/24/25/29/34 incomplete nested exports or missing revocation inputs risk stale or unauthorized prints. Block generic archives and require current operator policy, replay and revalidation. R30–35 concurrent load affects latency. Engineering retains separate serial, hosted and hardware gates. [Open items](../validation/PHASE_6B_COMPLETION_REPORT.md).
