# AI-Music-Director
Complete AI Music Director Studio

**Phase 6B research is ready for review.** See the [readiness decision](docs/validation/PHASE_6B_READINESS_REPORT.md), [instrument catalogue](docs/architecture/EXPANDED_INSTRUMENT_CATALOGUE.md) and [isolated audio experiment](docs/validation/PHASE_6B_FEASIBILITY_REPORT.md). The proposed expansion needs separate owner approval.

**Phase 6 is ready for offline review.** The [Music Director guide](docs/implementation/PHASE_6_MUSIC_DIRECTOR.md) walks through a brief, two arrangements, eight instrument roles, score and stem production, a stereo mix and a scoped revision. See the [completion report](docs/validation/PHASE_6_COMPLETION_REPORT.md) and [measured results](docs/validation/PHASE_6_TEST_RESULTS.md). Performer and engineer reviews and [Phase 5 qualification](docs/validation/PHASE_5_OUTSTANDING_QUALIFICATION.md) remain open.

On the production workstation, open `renders/Director/Listen` and compare LanternRiver.wav with LanternRiver-Revised.wav at 00:40–01:00. The [listening guide](docs/validation/PHASE_6_MUSICAL_REVIEW.md) covers the other three cues and the review forms. Media stays local. From any checkout use `python docs/validation/check_phase6.py` to validate the evidence, or add `--private` on the workstation to verify the audio and project files as well.

**Phase 5 Audio Laboratory is available for local review.** See the [operator guide](docs/implementation/PHASE_5_AUDIO_LAB.md), [measured patches](docs/architecture/PHASE_5_ACOUSTICS.md) and [test results](docs/validation/PHASE_5_TEST_RESULTS.md). Version 0.5.0 adds offline C++ rendering with an eight-part reference project. Full studio qualification remains open, including physical loopback.

**Earlier musical core** Run `uv sync --locked` and `uv run studio score --help`. See the [Phase 4 report](docs/validation/PHASE_4_COMPLETION_REPORT.md), [CLI examples](docs/implementation/CLI_REFERENCE.md), [Score IR](docs/implementation/SCORE_IR.md) and [foundation](docs/validation/PHASE_3_COMPLETION_REPORT.md). Version 0.4.0 edits symbolic music and projects it to MIDI and MusicXML. It has no audio renderer.

The goal is a local-first, open-source professional music and film sound studio. Agents direct editable scores, Indian and Western performances, synthesis, recording, Foley, SFX, dialogue, mixing and mastering. A web DAW and interactive 3D rooms will share actual production events. The baseline requires no paid model API or premium instrument.

Earlier design material includes the [Phase 2 report](docs/validation/PHASE_2_COMPLETION_REPORT.md), [original research](docs/research/PHASE_1_MASTER_RESEARCH.md), [blueprint](docs/architecture/MASTER_BLUEPRINT.md), [requirements](docs/planning/REQUIREMENTS.md) and [roadmap](docs/planning/IMPLEMENTATION_ROADMAP.md). See [validation instructions](CONTRIBUTING.md) and the [licence review](docs/licensing/LICENSING.md). Project licence selection awaits owner approval.

The planned open spatial engine does not implement or imply Dolby Atmos certification. Official Dolby Atmos deliverables require a compatible authorised workflow and applicable licensing or certification.
