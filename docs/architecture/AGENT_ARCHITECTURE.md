# Direction and job orchestration

The executive orchestrator enforces dependencies and budgets. The Chief Music Director approves creative proposals within delegated scope. Neither may bypass the operator. Roles below are logical jobs. A local rules worker can fulfil many roles without a model.

| Department | Input → reviewable result | Authority boundary |
|---|---|---|
| Researcher, spotting director, chief | cleared references, film → descriptors, spotting sheet, plan | human approves source scope and dramatic intent |
| Composer, orchestrator, conductor | plan → motifs, voiced score, tempo and dynamics | preserve locked themes and sync points |
| Supervisors, individual players | assigned voices → gesture plans, MIDI and curves | only their parts |
| Sound designer, Foley director and performers, dialogue editor | event map → sound lists, takes and edits | authorised assets only |
| Recording, mix, spatial and mastering engineers | takes → tracks, mix graph, scene, masters | write candidates only |
| Musicologist, originality auditor, technical QC and provenance agent | candidates → issues, evidence and release checklist | veto unresolved hard failures |

## Job protocol

A job carries version, ID, project and revision, role, dependency IDs, typed input digests, constraints, seed, resource limits, allowed outputs and acceptance predicates. Example performer scope is cue 23, violin 1, maximum two voices, locked cadence and 10 ms end tolerance. Result carries artifacts, metrics, exceptions, tool versions and proposed diff. Reject references outside the grant.

Validate acyclicity before dispatch. Ready → leased → running → validating → published or review. Expired worker results cannot overwrite a newer lease. Retry transient failures twice with the same key. Quarantine crashes, block policy failures, cancel downstream work on rejection and preserve accepted partial outputs. Never automatically repeat external side effects with unknown outcomes.

Host-driven mode accepts a complete plan. Hybrid requests reasoning at decision points. Independent mode uses an explicitly configured local or remote model with cost and time caps. On quota failure pause creative work and continue approved deterministic jobs. Log a short decision summary and evidence, excluding private reasoning.

[Acceptance tests](../planning/ACCEPTANCE_CRITERIA.md) · R01, R02 · [Decisions](../decisions/README.md)
