# Phase One Master Research and Architecture Blueprint: Open-Source Agentic Virtual Music Production Studio

## Executive feasibility, product definition and design rules

### Feasibility conclusion

The proposed system is technically feasible, provided it is treated as an **agentic music-production operating system** rather than as a single generative-music model. The strongest architecture is one in which AI agents make creative and engineering decisions, while conventional music-production technologies execute those decisions: MIDI and MusicXML for musical structure, virtual instruments and samplers for performance, synthesizers for sound design, plugin hosts and DAWs for rendering, DSP effects for mixing, ADM/Ambisonics for open immersive audio, and optional licensed Dolby tooling for official Dolby Atmos deliverables. VST3 is now available under an MIT-licensed SDK, LV2 is an open extensible plugin standard, Apple Audio Units remain the native Apple plugin architecture, and MusicXML 4.0 provides a standardised notation interchange format. citeturn984843search0turn984843search3turn984843search5turn614212search2

The system should therefore **not generate a final waveform directly from a prompt in the way that Suno-like systems do**. Its canonical production path should be:

```text
User / Film / Brief
        ↓
External Host Agent
Codex / Claude Code / Antigravity / Other MCP client
        ↓
Studio Orchestrator
        ↓
Chief Music Director
        ↓
Creative Plan + Cue Sheet + Musical Score
        ↓
Virtual Performer / Instrument / SFX / Foley Agents
        ↓
MIDI / automation / synthesis instructions
        ↓
VST3 / AU / LV2 / SFZ / SoundFont / synth engines / DAW
        ↓
Recorded stems
        ↓
Mix Engineer
        ↓
Immersive / Spatial Audio Engineer
        ↓
Mastering / QC
        ↓
WAV + stems + MIDI + MusicXML + project + provenance
```

This distinction is important. AI remains involved in authorship or production decisions, so the project must never promise that output is “non-AI” or guaranteed to evade AI-detection systems. Instead, its differentiator should be **traceable production provenance**: notes, controller automation, instruments, plugin settings, renders, edits, human approvals and final masters can all be retained. C2PA's current provenance work includes music-oriented workflows and support for Standard MIDI in its specification ecosystem, making provenance metadata a useful long-term interoperability target. citeturn105878search3turn105878search4

### The product should be defined as a studio OS

The recommended product identity is:

> **An open-source, local-first Agentic Studio OS for composing, performing, sound designing, mixing and mastering film, game and music audio through conventional software instruments and professional audio tools.**

“Music Director” is the creative leader inside the system, not the entire product.

The product should have four layers:

| Layer | Responsibility | Proposed status |
|---|---|---|
| **Studio Intelligence** | Music Director, orchestrators, performers, Foley, mix, spatial and QC agents | New project code |
| **Production Engine** | Score, MIDI, automation, rendering, plugin control, audio graphs | New project + open components |
| **Studio Adapters** | DAWs, VST3/AU/LV2, samplers, external tools, Dolby-compatible workflows | Adapter ecosystem |
| **Studio Experience** | Professional DAW-style web UI and animated 3D virtual studio | New project code |

The core should be usable without a browser. The visual studio is a client of the production system rather than the production engine itself. That separation is essential for deterministic offline rendering, unattended jobs, command-line use and integration with multiple coding agents.

### Non-negotiable architectural principles

The research supports the following project rules.

**Local-first** should mean that scores, source media, MIDI, stems, audio renders, databases and normal plugin processing remain on the user's machine unless they explicitly choose a remote service. The project itself should require no mandatory cloud model API.

**Zero mandatory paid audio subscriptions** is achievable for the core stack because open/free options exist for synthesis, sampling, plugin hosting, spatial audio and DAW-like processing. Surge XT is GPL-licensed and available across Windows, macOS and Linux; FluidSynth is an LGPL SoundFont synthesizer; sfizz provides an SFZ engine and plugin formats; Carla is an open plugin host supporting numerous plugin standards and audio backends. citeturn447086search2turn447086search7turn447086search18turn777592search0

“Zero mandatory subscriptions” does **not** mean every possible professional workflow is cost-free. Official Dolby products, many orchestral libraries, commercial samplers, professional DAWs and premium effects remain optional licensed components. The core repository must never redistribute those products or their protected sample content.

**Interoperability before vendor lock-in** should mean that internal musical projects do not depend on one DAW's proprietary session file. The authoritative project representation should contain open or documented data such as MIDI, MusicXML, WAV/BWF, automation, JSON/YAML metadata and assets. MusicXML explicitly exists to interchange musical information between applications rather than replace application-specific formats. citeturn614212search21turn614212search5

**Human editability** should be preserved at every stage. A user must be able to change a theme, chord, note, orchestration, articulation, instrument, cue timing, fader, spatial coordinate or effect without regenerating an entire soundtrack.

### What is verified versus what must be engineered

| Capability | Status |
|---|---|
| Host conventional VST3/LV2 plugins | **Verified underlying technology**; studio adapter must be built. VST3 SDK is MIT; LV2 is open. citeturn984843search0turn984843search3 |
| Host AU on macOS | **Verified underlying technology**; AU is Apple-specific. citeturn984843search5 |
| Automate plugins through an existing DAW | **Verified in selected DAWs**; REAPER exposes ReaScript and rendering controls, while Ardour supports Lua scripting and plugin automation. citeturn289520search14turn289520search20 |
| Create MIDI and notation | **Verified** through MIDI and MusicXML ecosystems. citeturn289520search0turn614212search2 |
| Open-source immersive rendering | **Verified components exist** through ADM, EAR, IEM and related tooling. citeturn398874search4turn502837search0turn502837search5 |
| Produce official Dolby Atmos masters without Dolby-compatible/licensed tooling | **No.** Open immersive audio and official Dolby deliverables must remain separate. citeturn398874search1turn398874search3 |
| Agent watches a movie, composes an entire professional score automatically | **Engineering goal**, supported by component technologies but not a solved turnkey workflow. Research demonstrates that symbolic music can be conditioned on video emotion and temporal boundaries, but film-quality direction remains a substantial orchestration and evaluation problem. citeturn641732academia5 |
| Animated virtual musicians driven by actual performance events | **Engineering goal**, straightforward when visual events originate from MIDI/automation/event-bus messages. |
| Guarantee that music will not be detected as AI-made | **Impossible to guarantee.** Provenance is the defensible design objective instead. |

## The virtual studio, creative intelligence and production departments

### Professional studio workflow

A feature-film-quality workflow is not simply “compose → export”. The system should emulate the division of labour found across scoring, sound editorial and mixing by separating creative decisions from technical execution.

The proposed high-level project lifecycle is:

```text
INGEST
  screenplay / idea / reference / video / movie
       ↓
SPOTTING
  scenes, dialogue, transitions, important beats, silence
       ↓
CREATIVE BRIEF
  themes, emotional arc, palette, tempo language, restrictions
       ↓
COMPOSITION
  motifs, harmony, rhythm, structure
       ↓
ORCHESTRATION
  instrument assignment, registers, articulations, dynamics
       ↓
PERFORMANCE
  expressive MIDI/automation + virtual instruments
       ↓
SOUND POST
  Foley, ambience, SFX, dialogue support
       ↓
EDIT
  timing, stems, transitions, conforming to picture
       ↓
MIX
  balance, EQ, compression, reverb, routing, automation
       ↓
IMMERSIVE MIX
  bed/object/ADM or other spatial representation
       ↓
MASTER / QC
  loudness, true peak, phase, clipping, deliverables
       ↓
VERSION / PROVENANCE
  revisions, approvals, lineage, archive
```

Film synchronisation should rely on explicit cue timing rather than expecting an LLM to “remember” the movie. Research on video-conditioned symbolic music has shown value in jointly modelling emotional information and temporal boundaries, including anticipation of scene cuts; this supports the proposed architecture in which the Film Analyst produces a machine-readable timeline which the Music Director consumes. citeturn641732academia5

### Chief Music Director intelligence

The Chief Music Director should **not literally impersonate or “become” a named composer**. It should construct a temporary **Style Profile** from permissible musical characteristics and then create an original work.

A Style Profile can describe:

```yaml
style_profile:
  identity_reference: "user-supplied reference name or era"
  output_goal: "original composition"
  tempo_language:
    range_bpm: [60, 128]
    rubato: moderate
  harmony:
    modality: [...]
    chord_density: [...]
    tension_methods: [...]
  melody:
    interval_character: [...]
    phrase_length: [...]
  rhythm:
    metres: [...]
    ostinato_tendency: [...]
  orchestration:
    families: [...]
    register_distribution: [...]
    doubling_patterns: [...]
  timbre:
    acoustic_electronic_ratio: 0.65
    synthesis_types: [...]
  dynamics:
    macro_arc: [...]
    micro_expression: [...]
  spatial:
    foreground_background_policy: [...]
  exclusions:
    - "no direct melody quotation"
    - "no reproduction of existing recording"
```

The source material for a profile should be converted into **abstract musical descriptors**, not retained as a directive to reproduce protected melodies, recordings or distinctive passages. U.S. copyright law, for example, distinguishes independently fixed sound recordings from copying a protected recording, but the Copyright Office has also highlighted that stylistic imitation can intersect with protectable expression and market concerns; this is another reason to use feature-level style analysis rather than “clone this artist exactly”. citeturn105878search2turn105878search8

A separate **Originality Auditor** should compare newly created motifs and passages against any user-supplied reference material available to the project and flag suspiciously close similarity before rendering. It should never be described as a legal guarantee.

### Agent hierarchy

The proposed permanent hierarchy is:

| Agent | Primary responsibility | Principal output |
|---|---|---|
| **Executive Studio Orchestrator** | Workflow, dependency graph, retries, budgets, approvals | Job graph |
| **Chief Music Director** | Overall musical concept and acceptance | Creative plan |
| **Reference Researcher** | Musical-era/style/instrument research | Style Profile |
| **Spotting Director** | Film segmentation and cue decisions | Spotting sheet |
| **Composer** | Motifs, melody, harmony, rhythm | Symbolic score |
| **Orchestrator** | Instrument allocation and voicing | Orchestrated score |
| **Conductor** | Tempo map, dynamics and performance direction | Performance plan |
| **Instrument Supervisors** | Family-specific interpretation | Part instructions |
| **Virtual Performer Agents** | Notes, CCs, articulation, expression | MIDI/automation |
| **Sound Designer** | Designed effects and synthesis | SFX assets |
| **Foley Director** | Physical event mapping | Foley cue sheet |
| **Foley Performers** | Footsteps, cloth, object sounds | Foley tracks |
| **Dialogue Editor** | Cleanup/edit metadata where authorised | Dialogue stem |
| **Recording Engineer** | Routing, gain staging, capture | Raw stems |
| **Mix Engineer** | Balance, processing and automation | Mix session |
| **Spatial Audio Director** | 3D scene/ADM/object placement | Immersive scene |
| **Mastering Engineer** | Delivery processing | Masters |
| **Musicologist / QA** | Theory, playability, continuity | QA report |
| **Originality Auditor** | Reference-overlap analysis | Similarity report |
| **Technical QC Agent** | Clipping, channel, file, sync, metadata | Technical report |
| **Provenance Agent** | Lineage and asset rights | Provenance manifest |

These need not correspond to independent expensive LLM calls. Most should be **roles and deterministic jobs** orchestrated by whichever external host agent is available. That keeps the core free of mandatory model APIs.

### Musical knowledge and expressive performance

The performance engine cannot merely quantise notes and vary velocity randomly. Computational music-performance research consistently treats expression as a combination of tempo, local timing, dynamics and articulation, while newer research continues to demonstrate that expressive timing is structurally dependent rather than simple uniform jitter. citeturn641732search2

The performer model should therefore expose, where musically appropriate:

| Dimension | Examples |
|---|---|
| Timing | anticipation, laid-back placement, phrase-level rubato |
| Dynamics | note velocity, CC1/CC11 curves, crescendi |
| Articulation | legato, staccato, tenuto, marcato, tremolo |
| Pitch | bends, slides, portamento, intonation |
| Timbre | mod wheel, breath/expression, filter/macros |
| Physical behaviour | bow direction, breath, fingering range, pedal logic |
| Ensemble behaviour | leader/follower timing and controlled asynchrony |
| Phrase behaviour | arrivals, releases, cadence shaping |

These rules should be instrument-specific. A violin agent, tabla agent, piano agent and synthesizer agent cannot share the same “humanisation” function.

### Instrument and equipment catalogue

The repository should contain **instrument definitions**, not copyrighted samples. Each definition describes capabilities, ranges, articulation names and adapters to installed instruments.

#### Orchestral and Western acoustic families

| Family | Instrument definitions |
|---|---|
| Strings | violin, viola, cello, double bass, harp |
| Woodwinds | piccolo, flute, oboe, cor anglais, clarinet families, bassoon families |
| Brass | French horn, trumpet, trombone, bass trombone, euphonium, tuba |
| Keyboards | piano, prepared piano, celesta, harpsichord, organ |
| Tuned percussion | timpani, marimba, vibraphone, xylophone, glockenspiel, tubular bells |
| Untuned percussion | snare, bass drum, cymbals, tam-tam, toms, shakers, auxiliary percussion |
| Plucked/fretted | acoustic/electric guitar, mandolin, banjo, bass guitar |

#### Indian instrument families

The architecture should treat Indian instruments as first-class performers rather than reducing them to General MIDI patches.

| Family | Example definitions |
|---|---|
| Plucked strings | sitar, sarod, veena, santoor |
| Bowed strings | sarangi, esraj/dilruba and regional variants |
| Winds | bansuri, shehnai, nadaswaram |
| Percussion | tabla, mridangam, ghatam, kanjira, dholak, dhol, tavil |
| Drone | tanpura/tambura |
| Keyboard/reed | harmonium |
| Folk/regional | configurable regional libraries rather than a fixed Western taxonomy |

Indian performance agents need techniques such as meend, gamaka, bols, tala-aware phrasing, drone relationships and idiomatic ornamentation where the selected instrument and musical tradition require them. These should be encoded as knowledge modules and tested with qualified musicians rather than inferred solely from MIDI.

#### Regional/world instrument packs

The core schema should support installable knowledge packs for East Asian, Middle Eastern, African, Latin American, South-East Asian, European folk and other traditions. The repository should avoid pretending that one global “ethnic instrument agent” can represent these traditions accurately. Each pack should have its own tuning, techniques, range, rhythmic concepts, articulation dictionary and review ownership.

#### Electronic production

Electronic departments should support subtractive, wavetable, FM, granular, physical-modelling and sample-based synthesis through installed plugins or standalone engines. Surge XT provides a useful fully open default synthesizer; FluidSynth can render SoundFonts; sfizz is suitable for SFZ-based sample instruments. citeturn447086search2turn447086search7turn447086search18

### Film, Foley, SFX and dialogue

The **Spotting Director** should produce a scene graph containing cuts, dialogue regions, important gestures, emotional trajectory, on-screen/off-screen sources, diegetic music and user-defined dramatic beats. PySceneDetect is BSD-licensed and provides content-aware shot/scene detection suitable as one input to this pipeline; it should be supplemented with audio/event analysis rather than treated as a full film-understanding system. citeturn473339search2turn473339search7

A movie can be processed progressively:

```text
Movie
 ├─ media metadata
 ├─ shots/scenes
 ├─ dialogue regions
 ├─ visual events
 ├─ emotional/semantic annotations
 ├─ music cue opportunities
 ├─ Foley cue opportunities
 └─ SFX / ambience regions
```

For long films, the Music Director should reason hierarchically: film → reel/act → sequence → scene → cue → bar/beat. This prevents a whole feature film from being passed repeatedly through a model context.

Foley should support two modes: **library retrieval** from user-owned/licensed assets and **synthesised/designed audio** from conventional DSP. Provenance must distinguish recorded, library, synthesised and externally generated assets.

Dialogue processing should remain a separate optional department. The default scope should be editing, alignment, level management and processing of user-provided dialogue. Voice cloning or actor imitation should not become an implicit feature; digital-replica rights are a distinct legal issue. citeturn105878search1

## Core technical architecture and agent communication

### Canonical architecture

The recommended architecture is event-driven and layered:

```text
┌─────────────────────────────────────────────────────────────┐
│                        CLIENTS                              │
│ Web Studio │ 3D Studio │ CLI │ Codex │ Claude │ Antigravity│
└───────────────────────────┬─────────────────────────────────┘
                            │
             MCP / CLI / local HTTP / WebSocket
                            │
┌───────────────────────────▼─────────────────────────────────┐
│                    STUDIO CONTROL PLANE                     │
│ Auth │ Project service │ Job scheduler │ Agent coordinator │
│ Asset registry │ Rights ledger │ Event bus │ Revision graph│
└───────────────────────────┬─────────────────────────────────┘
                            │
┌───────────────────────────▼─────────────────────────────────┐
│                     INTELLIGENCE PLANE                      │
│ Music Director │ Composer │ Orchestrator │ Film Analyst     │
│ Performers │ Foley │ SFX │ Mixer │ Spatial │ Mastering │ QA│
└───────────────────────────┬─────────────────────────────────┘
                            │
┌───────────────────────────▼─────────────────────────────────┐
│                     MUSIC DATA PLANE                        │
│ Score IR │ MIDI │ MusicXML │ Tempo map │ Automation │ Cues │
│ Instrument manifests │ Mix graph │ Spatial scene │ Metadata │
└───────────────────────────┬─────────────────────────────────┘
                            │
┌───────────────────────────▼─────────────────────────────────┐
│                     AUDIO EXECUTION                         │
│ Plugin host │ DAW adapters │ SFZ/SF2 │ Synths │ DSP │ Render│
└───────────────────────────┬─────────────────────────────────┘
                            │
┌───────────────────────────▼─────────────────────────────────┐
│                         OUTPUTS                             │
│ Stems │ WAV/BWF │ MIDI │ MusicXML │ Session │ ADM │ Reports │
└─────────────────────────────────────────────────────────────┘
```

The **Score IR** should be the project's main internal music representation. MIDI remains critical for execution, but MIDI alone does not naturally express all notation, orchestration, semantic roles or project intentions. MusicXML is useful for score interchange and notation; Standard MIDI remains the safe baseline for broad playback compatibility, while MIDI 2.0/UMP can be supported progressively for richer future control. The MIDI Association maintains MIDI 2.0, UMP, MIDI-CI, Profiles and Property Exchange while retaining interoperability with MIDI 1.0 ecosystems. citeturn289520search0turn289520search9turn614212search2

### Studio event protocol

Everything that occurs in the studio should emit an event. This is the key that simultaneously enables:

- auditability,
- live UI,
- 3D animation,
- undo/revisions,
- agent coordination,
- debugging,
- provenance,
- performance monitoring.

A proposed event envelope is:

```json
{
  "schema": "studio.event/1.0",
  "event_id": "evt_01...",
  "project_id": "prj_01...",
  "revision_id": "rev_042",
  "timestamp_ns": 1797292800000000000,
  "source": {
    "agent_id": "performer.violin.01",
    "component": "performance-engine"
  },
  "type": "music.note_on",
  "correlation_id": "job_01...",
  "payload": {
    "part_id": "violins_1",
    "pitch": 67,
    "velocity": 83,
    "channel": 1,
    "beat": 128.25,
    "articulation": "legato"
  }
}
```

Other event families should include:

```text
agent.created
agent.status.changed
agent.message
research.completed

film.scene.started
film.cut
film.dialogue.region
film.cue.marker

score.note.created
score.note.changed
score.harmony.changed
tempo.changed

music.note_on
music.note_off
music.cc
music.pitch_bend
instrument.articulation

audio.render.started
audio.render.progress
audio.render.completed
audio.meter

mixer.fader.changed
mixer.pan.changed
plugin.parameter.changed

spatial.object.position
spatial.bed.assignment

review.comment
review.approved
review.rejected

asset.created
asset.licensed
provenance.recorded
```

This protocol is a proposed project design, not an existing standard.

### Job and agent contracts

Every agent should consume and produce typed artefacts. Agents must not communicate only through prose.

A performer job could look like:

```yaml
schema: studio.job.performer/1.0
job_id: job_987
project: film_alpha
cue: cue_023
role: violin_1
input:
  score_ir: scores/cue_023.json
  instrument_profile: instruments/violin.yaml
  patch_profile: patches/my_orchestra/violin_legato.yaml
direction:
  emotional_intent: restrained_grief
  dynamic_arc: p_to_mf
  timing_character: elastic
  ensemble_role: lead_counterline
constraints:
  playable: true
  max_polyphony: 2
  preserve_sync_points: true
output:
  midi: performances/cue_023/violin_1.mid
  automation: performances/cue_023/violin_1.automation.json
acceptance:
  no_stuck_notes: true
  cue_end_tolerance_ms: 10
```

The Music Director should issue **intent and constraints**; the Instrument Performer should decide the idiomatic execution. This is closer to conductor/player collaboration than having one LLM write every CC value.

### MCP, CLI and host-agent compatibility

The studio should expose itself as an **MCP server**, not depend on a particular agent becoming a server. OpenAI's Codex tooling supports connecting to MCP servers, Claude Code supports MCP and project skills/subagents, and Google's Antigravity ecosystem supports MCP plus `SKILL.md`-style skills. citeturn656481search1turn643856search0turn643856search2turn656481search11

The current MCP specification has continued to evolve, including a 2026 protocol revision and corresponding SDK work, so the studio needs a versioned MCP adapter rather than baking protocol details into core business logic. citeturn656481search12turn656481search13

Initial MCP tools should be deliberately high-level:

```text
studio.create_project
studio.inspect_environment
studio.import_media
studio.analyse_film
studio.create_spotting_sheet
studio.create_music_brief
studio.compose_cue
studio.orchestrate_cue
studio.perform_part
studio.render_cue
studio.mix
studio.render_spatial
studio.master
studio.review
studio.revise
studio.export
studio.get_status
studio.get_events
```

Lower-level operations should appear as resources or dedicated tooling only when needed:

```text
instrument.list
instrument.describe
plugin.scan
plugin.get_parameters
plugin.set_parameter
midi.edit
timeline.marker
mixer.route
spatial.set_position
```

The CLI mirrors those operations:

```text
studio project create
studio scan plugins
studio film analyse movie.mov
studio cue compose cue-12
studio render cue-12
studio mix --revision rev-12
studio export --profile cinema
```

Agent packages should then be thin:

```text
integrations/
├── codex/
│   ├── AGENTS.md
│   └── skills/
├── claude/
│   ├── CLAUDE.md
│   ├── skills/
│   └── agents/
├── antigravity/
│   ├── AGENTS.md
│   └── skills/
└── mcp/
```

This makes Codex, Claude Code and Antigravity **clients of the same studio** rather than three separate products.

### Host subscriptions and autonomous agents

The project can require **zero paid model API keys**, but it cannot make an external coding agent free. The host agent's own account rules remain outside the studio.

As of 15 December 2026, Codex usage is included across several ChatGPT plans but usage allowances vary by plan, and OpenAI directs users to their usage dashboard for the applicable limits. Current ChatGPT/Codex allowances can be shared depending on plan, and complex model/tool usage can consume more allowance. citeturn769136search0turn769136search1

Claude's consumer products similarly apply session/weekly usage allowances across Claude surfaces, including Claude Code, with plan-specific behaviour and optional paid usage credits beyond included limits. citeturn911831search0turn911831search1

Google's current developer programme exposes Antigravity access levels through its plan structure rather than making the studio responsible for those quotas. citeturn769136search7turn769136search8

For that reason, autonomous operation should have three modes:

| Mode | LLM requirement | Mandatory extra API bill? |
|---|---|---|
| **Host-driven** | Codex/Claude/Antigravity conducts orchestration | No separate studio API |
| **Hybrid** | Host agent handles difficult reasoning; deterministic workers handle execution | No separate studio API |
| **Independent autonomous** | User supplies a compatible local model runtime or external model provider | Optional |

The core must continue rendering, scanning plugins, manipulating MIDI, running QC and exporting projects even when no LLM is available. “Agent” therefore means a software role, not necessarily “one model instance”.

## Audio engine, plugin ecosystem, professional mixing and immersive audio

### Plugin architecture

The recommended plugin priority is:

**VST3 first**, because the current SDK is MIT-licensed and can be integrated into an open-source host without the historical licensing friction of older VST SDKs. citeturn984843search0turn984843search1

**LV2 first-class**, particularly for Linux and open-source environments, because LV2 is an open extensible plugin standard supporting effects, instruments, state and UI extensions. citeturn984843search3turn984843search4

**Audio Unit adapter on macOS**, because AU is an Apple platform technology; AUv3 normally runs with process isolation, though macOS has additional hosting options. citeturn984843search5turn984843search6

A JUCE-based host is a practical candidate for the native execution layer because JUCE supports plugin-hosting/build targets across VST3, AU and LV2 configurations. citeturn984843search7turn984843search8

Carla should be investigated as both an immediate reference backend and optional host because it already provides multi-format plugin hosting, SF2/SFZ support, MIDI parameter control and OSC remote-control capabilities. citeturn777592search0

### Rendering topology

The engine should distinguish **real-time monitoring** and **offline final rendering**.

```text
Score IR
   ↓
Performance compiler
   ↓
MIDI + automation
   ↓
Instrument host
   ↓
Instrument audio
   ↓
Insert FX
   ↓
Track bus
   ↓
Section bus
   ↓
Music stem
   ├──────────────┐
Foley stem        │
SFX stem          ├→ mix bus → spatial scene → master
Dialogue stem     │
Ambience stem     │
   └──────────────┘
```

Every intermediate render should be reproducible from a revision, provided the plugin itself behaves deterministically.

The engine needs explicit management of sample rate, channel layout, buffer size, plugin latency, delay compensation, tail rendering, oversampling and offline-vs-real-time constraints. Plugins that cannot safely render faster than real time should expose that fact through a capability manifest.

### DAW strategy

The architecture should support **three execution levels**.

**Native Studio Engine** is the long-term portable backend. It owns plugin hosting, audio graphs and offline rendering without requiring a DAW.

**Open DAW adapter** provides a quick route to visual/manual work. Ardour has Lua scripting and plugin/automation APIs, is cross-platform and is open-source; users can build its source themselves, while its official binary distribution model should not be conflated with “everything is free”. citeturn289520search20turn777592search27turn777592search16

**Professional optional DAW adapter** should initially target REAPER because its ReaScript API exposes substantial project and render control, including rendering operations and stem-oriented workflows. REAPER itself is proprietary and therefore cannot be a mandatory dependency of the open studio. citeturn289520search14turn289520search19

This produces a sensible path:

```text
Phase A: MIDI + open synth/sampler + offline renderer
Phase B: Carla/Ardour adapters
Phase C: REAPER professional adapter
Phase D: native complete audio graph
Phase E: additional DAWs where automation APIs permit
```

### Free and premium compatibility matrix

| Component | Free/open path | Premium/optional path | OS observations |
|---|---|---|---|
| Synth | Surge XT | Serum, Diva, Pigments, Omnisphere, etc. | Surge XT supports Windows/macOS/Linux. citeturn447086search2turn447086search3 |
| SoundFont | FluidSynth | Commercial sample libraries | FluidSynth is cross-platform. citeturn447086search7turn447086search30 |
| SFZ | sfizz | Commercial sample engines | sfizz supports plugin builds including VST3/LV2/AU variants. citeturn447086search18turn447086search22 |
| General sampler | Open SFZ/SF2 path | Kontakt 8 / Kontakt Player libraries | Kontakt's current desktop support is macOS/Windows, not Linux. citeturn705263search0turn705263search1 |
| Orchestra | Redistributable/open-user assets selected separately | BBC Symphony Orchestra Discover/Core/Professional and other libraries | BBCSO Discover is available at no purchase price but remains a licensed proprietary library, not repository content. citeturn705263search4turn705263search5 |
| Plugin host | Carla / native host | REAPER/other commercial DAW | Carla supports multiple desktop platforms and formats. citeturn777592search0 |
| DAW | Ardour source build / native engine | REAPER, Logic, Cubase, Nuendo, etc. | Support differs by OS/plugin. citeturn777592search16turn777592search27 |
| Mixing FX | Open plugin ecosystem / internal DSP | FabFilter, iZotope and others | Premium adapters are optional; compatibility must be scanned locally. |
| Spatial | ADM/EAR + IEM + Ambisonics | Dolby-compatible professional toolchain | Open spatial output ≠ official Dolby deliverable. citeturn502837search0turn502837search5turn398874search3 |

The installer must **discover what is actually installed** rather than assume a library exists.

### Instrument capability manifests

Each installed patch needs a normalised profile:

```yaml
id: user.library.violin.legato
plugin:
  format: vst3
  identifier: "..."
musical:
  instrument: violin
  range:
    low: G3
    high: E7
  polyphony: 1
articulations:
  legato:
    trigger:
      type: keyswitch
      note: C0
  staccato:
    trigger:
      type: keyswitch
      note: D0
controllers:
  dynamics: CC1
  expression: CC11
  vibrato: CC21
render:
  preferred_sample_rate: 48000
rights:
  redistributable: false
```

The repository contains this metadata schema, **not the commercial plugin or samples**.

### Mixing and mastering architecture

The Mix Engineer should control:

- gain staging,
- pan/spatial placement,
- EQ,
- dynamics,
- saturation where requested,
- reverberation/delay,
- sidechain/routing,
- automation,
- stem balance,
- dialogue/music/SFX relationships.

Mastering should use named delivery profiles rather than one universal loudness target. ITU-R BS.1770-5 defines current programme-loudness and true-peak measurement algorithms, while EBU R128 version 5 retains a -23 LUFS programme-loudness recommendation for its broadcast context. That target is useful for a **broadcast profile**, not a universal music/film mastering rule. citeturn245560search0turn245560search2

FFmpeg includes a `loudnorm` filter implementing loudness-normalisation workflows, so it can be useful for automated measurements and utility renders; it should not replace the project's mastering engine or critical listening. citeturn289520search11turn289520search15

QC should measure at minimum:

```text
sample rate
bit depth
channel count/layout
duration and picture sync
sample peaks
true peak
integrated / short-term / momentary loudness as relevant
DC offset
clipping
silence/dropouts
phase/correlation
stem summation consistency
metadata validity
ADM validity when applicable
```

### Open immersive audio architecture

Open immersive audio should use a neutral internal **Spatial Scene Model**:

```yaml
scene:
  coordinate_system: studio_cartesian
  listener:
    x: 0
    y: 0
    z: 0
  sources:
    - id: violin_1
      mode: object
      position: {x: -0.45, y: 0.25, z: 0.1}
      width: 0.2
    - id: orchestra_room
      mode: bed
      layout: "7.1.4"
```

Adapters can translate this into:

- multichannel speaker layouts,
- Ambisonics,
- binaural monitoring,
- ADM metadata,
- DAW-specific panners,
- optional Dolby-compatible authoring.

The Audio Definition Model is standardised in ITU-R BS.2076, with ADM metadata designed for carriage in formats including BWF/BW64-related workflows. citeturn398874search4turn398874search6turn398874search8

The EBU EAR Production Suite already demonstrates an open VST3/REAPER-oriented workflow for creating ADM-based immersive and personalisable audio, and the EBU ADM Renderer supplies a reference implementation for rendering ADM to speaker layouts. citeturn502837search0turn502837search1

IEM's open plugin suite provides Ambisonics-based spatial tools across common plugin formats, making it suitable for open monitoring and experimentation. citeturn502837search5turn502837search12

### Dolby Atmos architecture

The project should have an **optional `atmos-adapter`**, not an open-source clone branded as Dolby Atmos.

Dolby's current Renderer workflow supports beds and audio objects, monitoring to speaker or headphone/binaural configurations and production of Dolby Atmos masters and re-renders. Dolby describes an Atmos music/content model in which beds and objects carry spatial metadata, and ADM BWF is a commonly used interchange/master representation in those workflows. citeturn398874search0turn398874search1

Dolby's licensing documentation makes clear that implementing licensed Dolby technology or using associated certification/branding can involve licensing agreements, fees and testing. citeturn398874search3

Therefore the correct architecture is:

```text
                  ┌─ Open ADM/BWF export
Spatial Scene ────┼─ Ambisonics export
                  ├─ multichannel render
                  ├─ binaural monitor
                  │
                  └─ OPTIONAL LICENSED ADAPTER
                        ↓
                  compatible DAW / Dolby tooling
                        ↓
                  official Atmos deliverable
```

The README should explicitly state:

> “The open-source spatial audio engine is not itself Dolby Atmos technology and does not imply Dolby certification. Official Dolby Atmos deliverables require a compatible licensed/certified workflow where applicable.”

A particularly important OS constraint is Dolby's current routing guidance: the standalone Renderer has different same-machine workflows across macOS and Windows; Dolby notes that Dolby Audio Bridge is macOS-only, while Windows workflows may require separate-machine routing or a DAW with integrated/native Atmos functionality. citeturn398874search1

This strengthens the case for keeping the internal spatial model vendor-neutral.

## Professional web studio and interactive three-dimensional studio

### Two interfaces over one engine

The web experience should contain **two synchronised workspaces**.

**Production Console** is a serious DAW/studio UI.

**Virtual Studio** is an immersive visualisation of the same project and events.

Neither should fake work. When a virtual pianist presses C4, that action should correspond to an actual `music.note_on` event. When a Mix Engineer Agent moves a fader, the view should originate from the real parameter change stored by the engine.

### Production Console specification

The main professional interface should include:

```text
┌────────────────────────────────────────────────────────────┐
│ Project | Transport | Timecode | Render | Revision | Users │
├──────────────┬─────────────────────────────┬───────────────┤
│ Studio Team  │       Film / Timeline       │ Inspector     │
│              │                             │               │
│ Director ●   │ Video                       │ Agent         │
│ Composer ●   ├─────────────────────────────┤ Instrument    │
│ Strings  ●   │ Music tracks                │ Plugin        │
│ Foley    ●   │ SFX / Foley / Dialogue      │ Automation    │
│ Mixer    ●   │ Markers / spotting cues     │ Spatial       │
├──────────────┴─────────────────────────────┴───────────────┤
│ Mixer / Piano roll / Score / Atmos view / Logs / Versions  │
└────────────────────────────────────────────────────────────┘
```

Core panels should include:

| Panel | Function |
|---|---|
| Video monitor | Picture playback, timecode, cue overlays |
| Timeline | Music, Foley, SFX, dialogue, markers and automation |
| Piano roll | MIDI edit |
| Score view | Notation/MusicXML |
| Mixer | Tracks, buses, sends, inserts, meters |
| Instrument rack | Installed patches and capability manifests |
| Spatial room | 3D object/bed placement |
| Agent team | Current task, reasoning summary, progress, approvals |
| Activity feed | Event bus |
| Revision graph | Compare/restore versions |
| Render queue | Offline jobs |
| Asset browser | Samples, recordings, licences |
| Provenance | Origin and edit history |

The browser should principally monitor and control the native engine. The Web Audio API is a browser audio-processing and synthesis API, and AudioWorklet enables low-latency custom audio processing away from the main UI thread, so they can support previewing, metering and browser-side monitoring. They should not be made the authoritative professional plugin-rendering backend. citeturn348489search1turn348489search4

Web MIDI is permission-sensitive and browser/platform dependent, so hardware MIDI should primarily enter through the native backend; browser MIDI can be an optional convenience feature. citeturn348489search0turn348489search3

### Virtual three-dimensional studio

The 3D studio should be designed as a **digital twin of project activity**, not a game that merely resembles a studio.

Rooms could include:

```text
Studio Lobby
  │
  ├── Music Director Control Room
  ├── Composition Suite
  ├── Orchestral Scoring Stage
  │     ├── Strings
  │     ├── Woodwinds
  │     ├── Brass
  │     └── Percussion
  ├── Indian / Regional Instrument Room
  ├── Electronic Synthesis Lab
  ├── Foley Stage
  ├── SFX Design Lab
  ├── Dialogue Suite
  ├── Machine Room / Plugin Rack
  ├── Mix Theatre
  ├── Immersive Spatial Theatre
  └── Mastering Room
```

React Three Fiber is a React renderer for Three.js, while current Three.js development includes WebGPU support; because WebGPU/browser capabilities continue to vary, the production design should preserve a WebGL fallback instead of requiring WebGPU for the basic studio. citeturn348489search16turn348489search29

The proposed 3D stack is:

```text
React / TypeScript
       ↓
React Three Fiber
       ↓
Three.js
       ↓
WebGPU when available
WebGL fallback
       ↓
WebSocket Studio Event Stream
```

### Event-driven animation

Example mappings:

| Production event | Visual consequence |
|---|---|
| `agent.status.changed=working` | Agent walks/sits at relevant station |
| `music.note_on` | Instrument mechanism/finger/key animation |
| `music.cc` dynamics | Bow pressure/breath/body animation intensity |
| `audio.render.started` | Render machine/studio status changes |
| `plugin.parameter.changed` | Corresponding virtual control moves |
| `mixer.fader.changed` | Console fader moves |
| `spatial.object.position` | Sound object moves in 3D theatre |
| `review.rejected` | Agent returns to workstation/revision indicator |
| `review.approved` | Cue status changes to approved |

For a piano, note events can map directly to keys. For drums, notes can map to drums/cymbals. For violin or flute, convincing finger/bow/breath animation is more complex and should initially be semantically approximate before high-fidelity motion systems are developed.

The visual layer must never be trusted as the authoritative state. It subscribes to studio state.

### Human interaction

A user should be able to select an agent and issue contextual instructions:

```text
"Cello, make bars 37–42 more intimate."
"Percussion, reduce density after the dialogue starts."
"Music Director, I prefer version B but retain version A's ending."
"Spatial Engineer, keep dialogue forward and move the storm overhead."
"Mix Engineer, reduce brass by 1.5 dB in cue 14."
```

The UI converts those into revision jobs with scoped diffs. The Music Director reviews cross-department consequences instead of regenerating everything.

This enables the most important workflow requirement: **fine-tuning rather than complete regeneration**.

## Repository, security, licensing, provenance and platform strategy

### Proposed GitHub repository

```text
agentic-studio/
├── README.md
├── LICENSE
├── CONTRIBUTING.md
├── SECURITY.md
├── THIRD_PARTY_NOTICES.md
├── AGENTS.md
│
├── docs/
│   ├── architecture/
│   ├── audio/
│   ├── music/
│   ├── spatial/
│   ├── atmos/
│   ├── instruments/
│   ├── agents/
│   ├── protocols/
│   ├── security/
│   └── licensing/
│
├── schemas/
│   ├── project/
│   ├── score/
│   ├── events/
│   ├── jobs/
│   ├── instruments/
│   ├── plugins/
│   ├── mix/
│   ├── spatial/
│   └── provenance/
│
├── core/
│   ├── project/
│   ├── timeline/
│   ├── event-bus/
│   ├── scheduler/
│   ├── revision/
│   └── asset-registry/
│
├── music/
│   ├── theory/
│   ├── composition/
│   ├── orchestration/
│   ├── performance/
│   └── notation/
│
├── agents/
│   ├── director/
│   ├── research/
│   ├── film/
│   ├── composer/
│   ├── orchestrator/
│   ├── performers/
│   ├── foley/
│   ├── sfx/
│   ├── mix/
│   ├── spatial/
│   ├── mastering/
│   └── qa/
│
├── audio-engine/
│   ├── graph/
│   ├── midi/
│   ├── dsp/
│   ├── plugin-host/
│   ├── renderer/
│   └── metering/
│
├── adapters/
│   ├── vst3/
│   ├── au/
│   ├── lv2/
│   ├── sfz/
│   ├── soundfont/
│   ├── carla/
│   ├── ardour/
│   ├── reaper/
│   └── dolby/
│
├── spatial/
│   ├── scene/
│   ├── adm/
│   ├── ambisonics/
│   └── binaural/
│
├── integrations/
│   ├── mcp/
│   ├── cli/
│   ├── codex/
│   ├── claude/
│   └── antigravity/
│
├── studio-server/
│
├── web-studio/
│   ├── daw-ui/
│   └── shared/
│
├── virtual-studio/
│   ├── scenes/
│   ├── avatars/
│   ├── instruments/
│   └── event-mapping/
│
├── tests/
│   ├── unit/
│   ├── integration/
│   ├── audio/
│   ├── musical/
│   ├── spatial/
│   ├── plugins/
│   └── golden/
│
├── examples/
├── tools/
└── packaging/
    ├── windows/
    ├── macos/
    └── linux/
```

The actual repository should remain monolithic until module boundaries stabilise; premature splitting into dozens of repositories would make cross-component changes harder.

### Asset licensing architecture

The project should ship **definitions and adapters**, not copyrighted instrument libraries.

Every asset should carry a rights record:

```yaml
asset_id: ast_2381
kind: sample
source: user_import
copyright_holder: unknown
licence: user_asserted
commercial_use: unknown
redistribution: false
transformations_allowed: unknown
project_use_approved: true
```

Creative Commons licences differ materially: CC0 can permit unrestricted reuse, while NoDerivatives licences prohibit adaptation and NonCommercial licences restrict commercial use. Therefore “found on the internet” can never be treated as a licence. citeturn105878search5turn105878search6

Before an asset enters a commercial export, the Rights Agent should report unresolved entries.

### Plugin security

Third-party audio plugins are executable native code. The studio should therefore treat plugin scanning as a security boundary.

Proposed safeguards are:

```text
separate scanner process
plugin allow/deny list
crash quarantine
timeout watchdog
hash/version database
sandbox where OS capabilities permit
no automatic internet access granted by studio
explicit user approval for unknown plugins
recovery after plugin crash
project file never executes arbitrary scripts automatically
```

The web frontend must never directly load native plugins.

Agent tools require similar boundaries. A Music Director should not inherit unrestricted shell or filesystem access merely because the external host agent has those permissions.

### MCP/tool security

Every studio tool should carry a permission category:

```text
READ_PROJECT
WRITE_SCORE
WRITE_AUDIO
CONTROL_PLUGINS
IMPORT_ASSETS
EXPORT_FILES
RUN_EXTERNAL_DAW
NETWORK_RESEARCH
DELETE_ASSETS
```

Potentially destructive or external operations should require explicit policy/approval. OpenAI's current plugin/agent ecosystem similarly distinguishes tool permissions and approval/trust controls, reinforcing the value of capability-scoped tools rather than a universal “run shell” function. citeturn656481search5turn656481search6

### Provenance model

Every rendered master should be traceable through:

```text
master.wav
  ↓
mastering revision
  ↓
mix revision
  ↓
audio stems
  ↓
instrument renders
  ↓
MIDI + automation
  ↓
Score IR
  ↓
creative plan
  ↓
user brief/reference/assets
```

The project should create a human-readable `PROVENANCE.json` sidecar immediately and investigate C2PA-compatible embedding/export as interoperability matures. Current C2PA specifications include provenance concepts relevant to creative software and MIDI workflows. citeturn105878search3turn105878search4

That provenance is more useful than trying to make an unverifiable statement that “no AI was involved”.

### Operating-system strategy

**macOS** should be the primary professional compatibility reference because it can combine VST3 and AU ecosystems and has particularly convenient Dolby routing options. AU itself is an Apple technology. citeturn984843search5turn398874search1

**Windows** should receive equal core-engine support and likely has excellent commercial VST3 availability; Dolby's current standalone workflow has routing differences compared with macOS, so Windows Atmos integration requires explicit architecture testing. citeturn398874search1

**Linux** should be a first-class open-source target for the engine, LV2, Surge XT, FluidSynth, sfizz, Carla and related tools, but users should not expect every commercial sample library to work there; for example, Native Instruments currently documents Kontakt desktop support for Windows and macOS. citeturn447086search2turn447086search7turn777592search0turn705263search0

The recommended release strategy is therefore:

```text
Core engine:        Windows + macOS + Linux
Professional QA:    macOS + Windows first
Open audio stack:   Linux fully supported
AU adapter:         macOS only
Dolby adapter:      platform-specific and optional
Premium libraries:  capability detected, never assumed
```

### Hardware profiles

There is no single meaningful hardware requirement for this project because a simple synthesizer cue and a full orchestral film mix differ dramatically. Instead, the installer should benchmark the machine.

Proposed, not vendor-mandated, profiles are:

| Profile | CPU/RAM | Storage | GPU |
|---|---|---|---|
| Developer/basic | modern 6+ core, 16 GB RAM | 100+ GB free | integrated acceptable |
| Serious music production | 8–16+ cores, 32 GB RAM | 1 TB NVMe | modest dedicated GPU useful |
| Large orchestral film project | high-core CPU, 64+ GB RAM | 2–4+ TB fast SSD | dedicated GPU for rich 3D |
| Large 3D/immersive workstation | high-end CPU, 64–128 GB RAM | fast multi-TB storage | strong dedicated GPU |

The audio engine must degrade gracefully: freeze/render instrument tracks, unload samples, use proxies for movie playback and disable expensive 3D rendering during final audio renders.

## Development roadmap, QA strategy and Codex implementation blueprint

### Development sequence

The project should **not begin by building the attractive 3D studio**. That would create a visual shell before the production system exists. Development should proceed from authoritative data outward.

| Stage | Objective | Exit criterion |
|---|---|---|
| **Foundation** | Schemas, project model, event bus, revision graph, CLI | Project can create/reopen/version deterministic state |
| **Musical core** | Score IR, MIDI, MusicXML, tempo maps | Editable score round-trips without loss in supported subset |
| **Instrument discovery** | Plugin/SFZ/SF2 scanning and manifests | Studio knows installed playable instruments |
| **Rendering engine** | Plugin hosting, offline render, stems | Reference MIDI produces repeatable stems |
| **Music Director** | Brief → creative plan → composition jobs | Multi-agent symbolic cue completes through validated contracts |
| **Performance intelligence** | Articulation/dynamics/timing | Instrument-specific expressive outputs pass musical QA |
| **Mix system** | Audio graph, buses, FX, automation | Automated mix is editable/reproducible |
| **Film scoring** | Picture analysis, spotting, cue synchronisation | Cue adheres to user-defined picture hit points |
| **Foley/SFX** | Sound-post pipeline | Separate editable stems and cue sheets |
| **Spatial audio** | Spatial scene, Ambisonics/ADM | Open immersive render passes metadata/audio validation |
| **Professional adapters** | REAPER/Ardour integrations | Round-trip or controlled render validated |
| **Optional Atmos** | Licensed compatible adapter | Tested only against authorised supported workflow |
| **Web Studio** | Complete production console | User can run/edit/approve a project visually |
| **3D Studio** | Event-driven digital twin | Visual actions follow actual studio events |
| **Universal agent packaging** | Codex/Claude/Antigravity packages | Same end-to-end workflow succeeds from each host |
| **Production hardening** | security, performance, installers, recovery | Release candidate passes cross-platform matrix |

This is deliberately more ambitious than an MVP while still preserving dependency order.

### Testing pyramid

#### Deterministic software tests

Core project logic, schemas, MIDI transforms, routing and asset calculations should have ordinary unit and integration tests.

Every schema needs:

```text
valid fixtures
invalid fixtures
forward-version behaviour
migration tests
round-trip tests
unknown-field policy
```

#### Audio golden tests

A collection of tiny reference projects should render through known engines. CI or dedicated audio test machines can compare:

```text
duration
channel layout
RMS/loudness ranges
peak/true peak
silence regions
spectral fingerprints
timing of transients
MIDI-to-audio onset alignment
```

Exact sample comparison should only be used where the source engine is deterministic.

#### Plugin compatibility laboratory

Each plugin/patch combination should record:

```yaml
status: pass | degraded | fail
scan: pass
instantiate: pass
midi: pass
automation: pass
offline_render: pass
state_restore: pass
crash_recovery: pass
sample_rates: [...]
os: [...]
plugin_version: ...
```

The project should publish compatibility results separately from the core source licence.

#### Musical QA

Automated checks should identify:

```text
out-of-range notes
impossible polyphony
missing articulation switches
stuck notes
voice crossing where unintended
unplayable jumps where instrument-specific
excessive repetition
harmony conflicts
orchestration masking heuristics
bad cue boundaries
missing cadential/transition handling
```

They must be supplemented by expert listener tests. Research on expressive performance shows that high-quality musical expression depends on interactions among timing, dynamics, articulation and musical structure, which cannot be reduced to a single mechanical “humanise” metric. citeturn641732search2

#### Film-scoring QA

For each cue:

```text
start sync error
end sync error
hit-point error
dialogue collision score
scene-transition alignment
theme continuity
dynamic trajectory
revision compliance
```

Video-conditioned symbolic-music research demonstrating explicit temporal-boundary conditioning supports treating picture synchronisation as a measurable first-class property. citeturn641732academia5

#### Immersive QA

Open spatial tests should validate ADM metadata where used, object coordinates, speaker mappings, channel ordering, binaural output and render equivalence against reference layouts. ITU ADM and EBU tooling provide the standards/reference basis for this work. citeturn398874search4turn502837search1

Official Atmos QA belongs in the optional licensed compatibility layer rather than being claimed by the open renderer. citeturn398874search3

### Acceptance benchmarks for the finished system

The system should eventually prove the following end-to-end scenarios.

**Idea-only score:** user gives a textual story and musical brief; studio creates an original two-minute cue, editable score, MIDI, stems and stereo master.

**Clip score:** user imports a scene; studio creates spotting markers, synchronises music to key moments and revises only a selected passage after feedback.

**Feature-film workflow:** movie is divided into sequences/cues, recurring themes remain traceable, stems survive revisions and project state can be resumed without passing the whole film repeatedly to an LLM.

**Instrument swap:** user replaces an open SFZ violin with a commercial library; performance semantics are translated through its capability manifest without rewriting the composition.

**No-premium workflow:** a fresh supported machine can complete a demonstrator project using only redistributable/open components and user-approved free assets.

**Professional workflow:** the same project can use optional premium libraries/DAW plugins without modifying the core score representation.

**Open immersive workflow:** project produces a standards-oriented spatial master and binaural/multichannel monitoring without Dolby-branded dependencies.

**Licensed Atmos workflow:** where a user owns a compatible Dolby-enabled toolchain, the adapter transfers the project into the authorised workflow without falsely representing the open renderer as Dolby technology.

**Multi-host workflow:** Codex, Claude Code and Antigravity can each operate the same installed studio through MCP/CLI without separate project implementations. MCP support is present in all three relevant ecosystems, although their exact host packaging and usage rules differ. citeturn656481search1turn643856search0turn656481search11

### Instructions that should be given to Codex before implementation

Codex should receive the following architectural contract:

```text
PROJECT MISSION

Build a local-first open-source agentic music-production studio.
AI agents direct conventional music-production tools; the core system
must not depend on an external text-to-music service.

ARCHITECTURAL RULES

1. Treat schemas and project state as authoritative.
2. Keep the audio engine independent of the web UI.
3. Keep the 3D studio independent of audio rendering.
4. Every meaningful action must emit a typed studio event.
5. Never encode commercial instrument assumptions into core composition.
6. Translate musical intent through instrument capability manifests.
7. Preserve MIDI, automation, stems and revision history.
8. Keep open spatial audio separate from official Dolby integrations.
9. Never redistribute proprietary samples/plugins.
10. Never require a paid model API.
11. Expose high-level MCP and CLI tools over the same core services.
12. Do not build host-agent-specific logic into the studio kernel.
13. Make destructive/external operations permission scoped.
14. Test all schemas and render pipelines before adding visual polish.
15. Prefer deterministic execution workers over LLM calls where reasoning
    is unnecessary.
16. Store provenance and licence information alongside every asset.
17. Never promise AI-detector avoidance.
18. Never claim that style-informed output is the work of the referenced
    composer.
19. Human edits and approvals must be first-class revision events.
20. Build progressively toward full professional capability; do not
    constrain the architecture to the first demonstrator.
```

### Recommended first engineering milestone

Although the long-term architecture is a complete studio, the first milestone should deliberately test the riskiest foundational claim:

```text
Text brief
   ↓
Music Director plan
   ↓
Score IR
   ↓
4–8 instrument parts
   ↓
expressive MIDI
   ↓
open/free instruments
   ↓
independent stems
   ↓
automated editable mix
   ↓
WAV master
   ↓
user: "change only the cello in bars 17–24"
   ↓
partial revision
   ↓
new master + retained provenance
```

That milestone proves the project's central premise: **agents can operate an editable conventional production pipeline rather than merely ask a generative music model for another waveform**.

Only after that pipeline is reliable should the project add movie-scale cue management, Foley, richer mixing, ADM/spatial workflows, optional licensed Dolby integration and finally the photorealistic virtual studio.

### Final architectural decision

Phase One supports proceeding with development. No fundamental technical blocker prevents the proposed system from being built, but several parts should be described accurately:

The open-source project **can** provide composition, MIDI, notation, virtual-instrument control, synthesis, plugin hosting, audio rendering, DAW automation, Foley/SFX workflows, professional-style mixing, open spatial audio, live monitoring, a DAW-like website, 3D agent visualisation and host-agent interoperability using technologies that already exist in the relevant ecosystems. citeturn984843search0turn777592search0turn289520search14turn502837search0turn656481search1

The project **can** be designed so that no separate paid LLM API and no paid audio subscription is mandatory for its baseline operation, while users can add premium instruments and professional DAWs. Host-agent usage remains governed by the user's Codex, Claude or Antigravity plan rather than by this repository. citeturn769136search0turn911831search0turn769136search7

The project **cannot** legitimately equate an open ADM/Ambisonics renderer with an officially licensed Dolby Atmos toolchain. It should implement a powerful vendor-neutral spatial engine and provide an optional bridge to legitimate Dolby-compatible tools for users who require official Atmos deliverables. citeturn398874search3turn398874search4turn502837search1

And the project should **not** be marketed around defeating AI detection. Its technically stronger differentiator is that every composition can remain structurally editable and its production lineage can be preserved—from brief to score to performance data to plugin render to mix to master. Provenance standards such as C2PA provide a useful direction for making that lineage increasingly portable and verifiable. citeturn105878search3turn105878search4