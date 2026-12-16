# Reviewing the design

Reference requirement IDs and the affected decision in each change. State the trade-off, failure behavior, licence impact and measurable verification. For a changed interface provide a sample, migration and rejection case. For new software or content include exact provenance and distribution terms. Hold production contributions for phase approval and licence review.

Run from the repository root with Python 3.12+ and an approved local FFmpeg installation.

```text
python docs/validation/check_docs.py
python docs/validation/probe.py
git diff --check
```

Record platform and build differences. The tone is generated temporarily. Do not update baselines solely to silence a failure. Inspect staged files for sensitive material and binary assets. Use focused commits and normal pushes only. Report security problems privately to the maintainer without publishing credentials or user projects.

For the installed foundation, run the [locked developer checks](docs/implementation/CORE_INFRASTRUCTURE.md). Keep generated sessions private in the ignored sessions directory. Phase 3 is authorized through foundation review only.
