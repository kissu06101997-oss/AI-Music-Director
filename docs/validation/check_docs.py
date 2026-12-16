"""Check project inventories, local links, coverage and the offline evidence ledger."""
import hashlib
import json
from pathlib import Path
import re

root = Path(__file__).resolve().parents[2]
required = """
README.md
AGENTS.md
CONTRIBUTING.md
.gitignore
docs/architecture/AGENT_ARCHITECTURE.md
docs/architecture/COMPOSITION_ENGINE.md
docs/architecture/FILM_ENGINE.md
docs/architecture/INSTRUMENT_ENGINE.md
docs/architecture/AUDIO_ENGINE.md
docs/architecture/MIXING_AND_MASTERING.md
docs/architecture/FOLEY_AND_SFX.md
docs/architecture/DOLBY_ATMOS.md
docs/architecture/SYSTEM_ARCHITECTURE.md
docs/architecture/WEBSITE_ARCHITECTURE.md
docs/architecture/THREE_D_STUDIO.md
docs/architecture/STUDIO_ARCHITECTURE.md
docs/architecture/MCP_ARCHITECTURE.md
docs/architecture/SECURITY_ARCHITECTURE.md
docs/architecture/MASTER_BLUEPRINT.md
docs/planning/REQUIREMENTS.md
docs/planning/TECH_STACK.md
docs/planning/IMPLEMENTATION_ROADMAP.md
docs/planning/TESTING_STRATEGY.md
docs/planning/ACCEPTANCE_CRITERIA.md
docs/planning/RISK_REGISTER.md
docs/planning/PROJECT_STATUS.md
docs/decisions/README.md
docs/licensing/LICENSING.md
docs/licensing/THIRD_PARTY_DEPENDENCIES.md
docs/validation/FEASIBILITY_REPORT.md
docs/validation/PHASE_2_COMPLETION_REPORT.md
docs/implementation/PHASE_3_IMPLEMENTATION_PLAN.md
docs/implementation/CORE_INFRASTRUCTURE.md
docs/implementation/PROJECT_ENGINE.md
docs/implementation/EVENT_SYSTEM.md
docs/implementation/JOB_SCHEDULER.md
docs/implementation/REVISION_ENGINE.md
docs/implementation/ASSET_REGISTRY.md
docs/implementation/TIMING_ENGINE.md
docs/implementation/CLI_REFERENCE.md
docs/licensing/PHASE_3_DEPENDENCIES.md
docs/validation/PHASE_3_TEST_RESULTS.md
docs/validation/PHASE_3_COMPLETION_REPORT.md
docs/implementation/PHASE_4_IMPLEMENTATION_PLAN.md
docs/implementation/SCORE_IR.md
docs/implementation/TEMPO_AND_METER.md
docs/implementation/MUSICXML_INTERCHANGE.md
docs/implementation/MIDI_INTERCHANGE.md
docs/implementation/ARTICULATION_COMPILER.md
docs/implementation/TRADITION_PROFILES.md
docs/licensing/PHASE_4_DEPENDENCIES.md
docs/validation/PHASE_4_TEST_RESULTS.md
docs/validation/PHASE_4_COMPLETION_REPORT.md
docs/implementation/PHASE_6_MUSIC_DIRECTOR.md
docs/licensing/PHASE_6_DEPENDENCIES.md
docs/validation/PHASE_5_OUTSTANDING_QUALIFICATION.md
docs/validation/PHASE_6_COMPLETION_REPORT.md
docs/validation/PHASE_6_MUSICAL_REVIEW.md
docs/validation/PHASE_6_TEST_RESULTS.md
docs/validation/PHASE_7_READINESS.md
""".split()
readiness = root / "docs/research/PHASE_4_READINESS_RESEARCH.md"
if hashlib.sha256(readiness.read_bytes()).hexdigest() != (
    "bb3e4a443979c339afe0dbcee81af65857ca6c08a7b77a4695b19e9e31b16e85"
):
    raise ValueError("Phase 4 research archive changed")
source = root / "docs/research/PHASE_1_MASTER_RESEARCH.md"
if hashlib.sha256(source.read_bytes()).hexdigest() != (
    "505217a7e5a68d08c3e69b33c66af6e6be13c39730ef25b282a47e238170d0ac"
):
    raise ValueError("Research archive changed")
lines = source.read_text(encoding="utf8").splitlines()
for name in required:
    path = root / name
    body = path.read_text(encoding="utf8")
    if not body.strip():
        raise ValueError(name)
    for link in re.findall(r"\]\(([^)]+)\)", body):
        if link.startswith("https://"):
            continue
        target, _, anchor = link.partition("#")
        dest = (path.parent / target).resolve()
        if not dest.is_relative_to(root) or not dest.is_file():
            raise ValueError((name, link))
        if anchor and (dest != source or not 1 <= int(anchor[1:]) <= len(lines)):
            raise ValueError(link)
    for example in re.findall(r"\x60{3}json\n(.*?)\n\x60{3}", body, re.S):
        json.loads(example)

planning = root / "docs/planning"
rows, tests = [
    [s.split(" | ") for s in (planning / f"{name}.md").read_text(encoding="utf8").splitlines()
     if s.startswith("| R") and re.match(r"\| R\d\d ", s)]
    for name in ("REQUIREMENTS", "ACCEPTANCE_CRITERIA")
]
decisions = (root / "docs/decisions/README.md").read_text(encoding="utf8")
expected = [f"| R{i:02}" for i in range(1, 36)]
for table in (rows, tests):
    if [r[0] for r in table] != expected:
        raise ValueError("Missing or duplicate ID")
for row, test in zip(rows, tests):
    design = re.search(r"\((.*?)\)", row[3])[1]
    if (row[5].split()[0] != test[1] or f"| {row[4]} |" not in decisions or
            row[0][2:] not in (planning / design).read_text(encoding="utf8")):
        raise ValueError(row)
print("PASS archive, inventory, local links, JSON examples, 35 design/decision/phase/test mappings")

if __name__ == "__main__":
    from check_phase6 import main as check_phase6

    check_phase6(private=False)
