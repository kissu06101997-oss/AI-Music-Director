# Director and mix readiness research

Scope is the [roadmap](../planning/IMPLEMENTATION_ROADMAP.md), decisions D1–15 and the [seven Phase 6 gates](../planning/ACCEPTANCE_CRITERIA.md). Evidence review at a6dd3eb. External references inform options. None establishes a studio integration, musical quality, universal client support or distribution clearance.

## Repository evidence

[Store](../../src/studio/store.py), [jobs](../../src/studio/jobs.py) and [music service](../../src/studio/music_service.py) supply revision, grants, scoped edit and job primitives. [Phase 4 tests](../validation/PHASE_4_TEST_RESULTS.md) establish bounded projections and controller safety. [Audio service](../../src/studio/audio_service.py) and [prints](../validation/PHASE_5_FINAL_AUDIO.json) supply candidate audio and applied actions for seven native tracks. The eighth uses SMF. The measured sum is dry. These are building blocks. A creative planner, general listening critic, production mix graph and calibrated mastering suite still need implementation.

## Reasoning, tools and execution

Follow the [agent architecture](../architecture/AGENT_ARCHITECTURE.md). Separate operational authority from artistic proposals. The executive schedules ready work within grants. The Chief proposes a brief interpretation, identifies conflicts, compares motifs and commissions a revision. Supervisors assign only named parts. Players submit curves. Quality roles can stop publication. A single host may drive several logical roles. Report rules, host, local model and human origins accurately. Log concise decisions with evidence, never private reasoning.

| Candidate | Evidence | Design choice and verification |
|---|---|---|
| Host supplies structured proposals | [MCP lifecycle](https://modelcontextprotocol.io/specification/2025-11-25/basic/lifecycle) defines negotiation and initialization | Start with versioned JSON over the existing CLI. A later stdio adapter negotiates capabilities and shares the same authorization service. Host availability and subscription terms vary. Test plain CLI without a model or network first |
| Optional local inference | [llama.cpp server](https://github.com/ggml-org/llama.cpp/blob/master/tools/server/README.md) documents local serving and constrained output options | Evaluate user-configured loopback only after opt-in. Pin server, weights, template, licence and context separately. Cap tokens, memory, attempts and deadline. Reject malformed output before any write. No server required, no automatic paid failover |
| Hierarchical jobs | [Python graphlib](https://docs.python.org/3/library/graphlib.html) offers topological sorting and cycle detection | Use as an independent DAG test oracle. Keep the existing durable writer for leases, idempotency and publication. Free-form agent chat cannot establish transaction scope or replay |
| Hybrid decisions | [Studio operations](../architecture/MCP_ARCHITECTURE.md) identify proposed rights | Pause on ambiguous intent, missing provider or exhausted budget. Continue only approved deterministic work. Treat returned text, web references and project metadata as untrusted data. Bind grants to actor and revision, never prompt content |

Codex, Claude Code, Antigravity and generic clients remain targets. Use the same normalized fixture across hosts. No per-host write bypass or assumptions about tool availability. Full 18-operation parity, skills and HTTP packaging remain Phase 13.

## Creative representation and research

A brief should store intended use, dramatic beats, mood trajectory, duration, tradition, tonal centre, meter, ensemble, prohibited sources, locks and questions. Return two contrasting plans with section budgets and reusable motif IDs. Ask the operator to resolve incompatible tempo, form and duration constraints. Store chosen and rejected directions. Freeze the approved plan before generating notes.

[Music Transformer](https://arxiv.org/abs/1809.04281) studies long-range musical structure with relative attention. It motivates testing recurrence across distant sections. It does not supply a qualified tradition model or a deterministic editing contract. Prefer seeded phrase construction first. Generate a contour and rhythmic cell, then sequence, augment, fragment, answer or reharmonize while preserving declared anchors. Score candidates against cadence placement, register, density, repetition distance and section contrast. Reject hard violations before ranking. Save actual model output for replay because a seed alone cannot guarantee reproducible inference.

Research workers should record source, permission, timestamp, uncertainty and abstract measurements such as tempo distribution, onset density, phrase lengths, register balance and instrumental texture. Exclude prompts to imitate a named work. Keep original reference media outside shareable artifacts. Compare every candidate voice and cross-bar window against authorized references using signed pitch intervals and rational duration ratios. Check pitch-only transpositions independently so rhythmic edits cannot hide a match. Log both time spans, matched features and the human disposition. Common scales can trigger false positives. Unseen references and transformed quotations can escape matching. This screen cannot certify originality.

## Tradition-aware performance

[Music21 voice-leading tools](https://www.music21.org/music21docs/moduleReference/moduleVoiceLeading.html) provide a comparison point for interval motion and part-writing checks. Evaluate on generated test pairs before considering a dependency. A lightweight native rule set can enumerate inversions and playable registers, penalize leaps and crossings, and choose low-motion voicings over successive chords. Apply parallel-motion warnings only where the selected style requires them. Respect written versus sounding pitch, divisi, breath and bow budgets. Preserve chord spelling through transposition.

[CMMR research on Carnatic motif discovery](https://cmmr2021.github.io/proceedings/pdffiles/CMMR2021_proceedings.pdf#page=124) explores recurring patterns in pitch tracks. This supports comparing continuous phrase contours alongside discrete swaras. It cannot establish raga grammar. Maintain separate, reviewer-authored Hindustani and Carnatic profiles with tonic-relative tuning, directional movement, characteristic phrases, resting degrees and ornament constraints. Represent cycle subdivisions, accents and return points with exact beats. Preserve school-specific bol mappings. Test meend continuity, gamaka endpoints, sam alignment where applicable and incompatible combinations. Do not impose Western chord completion on raga phrases. Mixed briefs require explicit part-level profiles and review.

Resolve each player against [measured capabilities](../validation/PHASE_5_ACOUSTIC_FIDELITY.md). A performer can request velocity, articulation, continuous bends and expression only within the selected patch domain. Reserve channels through release, check overlaps and reject exhaustion. A missing breath instrument may have a symbolic part and a blocked print. Never substitute a generic waveform. Compare the same performance with controllers removed before crediting a control. Keep Q3 warnings visible and separate acoustic experiments from approved bindings.

## Listening, mix and mastering

[FFmpeg filter documentation](https://ffmpeg.org/ffmpeg-filters.html) describes ebur128, astats, silencedetect and loudnorm. Evaluate a local worker for reproducible diagnostics. Independently verify meter output against [ITU-R BS.1770-5](https://www.itu.int/rec/R-REC-BS.1770-5-202311-I/en) and [EBU test material](https://tech.ebu.ch/publications/ebu_loudness_test_set) with published tolerances and usage terms. Record exact build and vector manifest. A successful tone smoke test cannot validate intersample peaks, gating or channel weighting.

Propose deterministic sample scans for clipping and invalid values, expected-active masks for silence, signed correlation against a known reference for inversion and lag search around annotated transients for offset. Store start/end frame, window length, channel, value, threshold and evidence digest. Low correlation on unrelated stereo material needs review. Do not automate polarity correction from that statistic alone. A musical critique can compare phrase contour, target dynamics, repetition and density against the brief. Human reviewers resolve phrasing, idiom and masking.

Implement [D5](../architecture/MIXING_AND_MASTERING.md) as an acyclic dry and return graph. Align sidechain detector and program latency, persist breakpoint units and interpolation, render every shared return once. Verify unity at the linear pre-master tap. Compression and limiting are nonlinear, so separately print and remeasure the finished master after conversion. Treat broadcast as one named profile. Retain independent profile decisions for other media.

Feedback loop proposal: identify a timecoded problem, suggest one scoped diff, check locks and originality, obtain required approval, reprint affected descendants, compare with prior audio, and retain both decisions. Stop on rejection, no benefit, budget exhaustion or stale revision. Derive future Three.js activity from committed job transitions and acknowledged musical actions only. Paused inference is a waiting state. Never synthesize a progress percentage or claim live alignment from an offline schedule.

## Adoption constraints

Keep the existing lock. No package, model, recording, corpus or test vector was added. Before adoption record exact version, dependencies, notices, weight and dataset permissions, distribution restrictions, resource profile and offline fallback. Prefer existing tools when equivalent. Evaluate model-assisted planning against the same locked brief and independent player review as the rules path. A better subjective result cannot override a grant, safety or export failure.
