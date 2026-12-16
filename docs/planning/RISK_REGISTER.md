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
