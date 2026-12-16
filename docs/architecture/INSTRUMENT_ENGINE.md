# Instrument knowledge and performance

Keep three independent records. A tradition pack identifies review owner, tuning, phrase constraints, rhythmic vocabulary and examples. An instrument definition adds range, physical limits and playable techniques. A local patch binding records format, stable vendor ID, version, binary and preset digests, sample availability, key switches by numeric note, CC ranges, bend depth, latency, release, supported rates, offline safety and rights. The full [Phase 1 catalogue](../research/PHASE_1_MASTER_RESEARCH.md#L230) is the coverage baseline.

| Family | Intent → realization | Failure check |
|---|---|---|
| Sitar, sarod, veena, bowed strings and winds | tonic-relative pitch, meend or gamaka → sampled pitch curve or dedicated articulation | verify depth, finger travel and breath against pack |
| Tabla, mridangam and regional percussion | tala cycle, subdivision, bol and hand → mapped strokes and accents | reject unmapped strokes and impossible hand overlaps |
| Tanpura and harmonium | drone relation, tuning, key and bellows plan → sustained layers | check tuning drift and release |
| Western strings, brass, woodwinds | phrase, slur, dynamics → bow or breath, switches, CC1/11 | check range, divisi, phrasing and switch lead |
| Keys, harp, guitar and percussion | voicing, pedalling, damping and strikes → independent attacks and releases | check reach, resonance and collisions |
| Electronic and regional extensions | subtractive, FM, granular, wavetable, modelling or sample macros and reviewed regional dictionaries | require parameter bounds and pack-specific tests |

Allocate independent channels for simultaneous incompatible bends. Set range before onset, release sustain and reset bend at safe boundaries. Separate switches from sounding notes. Human timing follows conductor and phrase with a recorded seed, constrained at hits. Never flatten an unsupported ornament silently.

For example, a monophonic legato patch cannot play a double stop. Offer two instances, another binding or an approved revoicing. A library swap recompiles only binding-dependent data. Missing content leaves a relink request and any authorised frozen preview. No copied presets or samples in the catalogue.

[Acceptance tests](../planning/ACCEPTANCE_CRITERIA.md) · R06, R07, R35 · [Decisions](../decisions/README.md)

## Phase 5 readiness refinement

Instrument identity, physical constraints and tradition remain independent of local presets. Intersect these with probed patch and platform capabilities at binding time. Preserve missing and denied reasons. See the [family catalogue](INSTRUMENT_CAPABILITY_CATALOGUE.md), [proposed record boundaries](../implementation/INSTRUMENT_CAPABILITY_CONTRACTS.md) and [twin design](DIGITAL_TWIN_INSTRUMENT_ARCHITECTURE.md). Rendering must work with no visual assets and no model provider.
