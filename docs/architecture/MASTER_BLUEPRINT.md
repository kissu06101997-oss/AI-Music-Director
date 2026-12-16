# AI Music Director | Phase 2 design baseline

A director turns a story into a plan that a musician can inspect and change. The durable result is a session containing original material, performances, recorded takes, routing and approvals. A stereo master is one output of that session. A project can continue when the model, website or external DAW goes away.

## Read the design in production order

1. [System](SYSTEM_ARCHITECTURE.md) owns revisions and time. [Security](SECURITY_ARCHITECTURE.md) authorizes all entry points including [external agents](MCP_ARCHITECTURE.md).
2. [Studio workflow](STUDIO_ARCHITECTURE.md) and [department roles](AGENT_ARCHITECTURE.md) turn a brief or [picture](FILM_ENGINE.md) into approved cues.
3. [Composition](COMPOSITION_ENGINE.md) owns notes and intent. [Performers](INSTRUMENT_ENGINE.md) own expressive execution. [Sound editorial](FOLEY_AND_SFX.md) adds effects, dialogue and ambience.
4. [Audio](AUDIO_ENGINE.md) captures and prints stems. [Mix and mastering](MIXING_AND_MASTERING.md) and [immersive delivery](DOLBY_ATMOS.md) produce profile-specific packages.
5. [Web DAW](WEBSITE_ARCHITECTURE.md) and [3D rooms](THREE_D_STUDIO.md) observe the same engine. Both submit edits through the same review path.

## First proof and long horizon

After approval, build from schema fixtures to a two-minute cue with four to eight parts including cello. Save MIDI, notation, independent stems, automation, editable mix and master. Revise bars 17–24 and prove isolation. This exercises dependency tracking before film-scale edits. Keep reel anchors, tuning, routing, rights, channel layouts and revision IDs in the foundation so later feature films and immersive projects need no incompatible fork.

Follow the [roadmap](../planning/IMPLEMENTATION_ROADMAP.md). Every schema change requires migration and rejection fixtures. Publish compatibility per tested configuration. Neither feasibility evidence nor a successful reference cue establishes professional artistic quality.

[Acceptance tests](../planning/ACCEPTANCE_CRITERIA.md) · R32 · [Decisions](../decisions/README.md)
