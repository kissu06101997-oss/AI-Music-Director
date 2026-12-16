# Music Director | offline operator guide

Use the [plan](PHASE_6_IMPLEMENTATION_PLAN.md), [source terms](../licensing/PHASE_6_DEPENDENCIES.md) and [qualification register](../validation/PHASE_5_OUTSTANDING_QUALIFICATION.md) alongside this guide. Owner approval of D16 covers offline development. Keep generated media and decisions private. For a first listen use the [review guide](../validation/PHASE_6_MUSICAL_REVIEW.md).

## From an idea to a print

Use the repository checkout and the [locked setup](CORE_INFRASTRUCTURE.md). These commands run in PowerShell. Pick a fresh project name. Stop on a nonzero exit. A project uses the current head as a precondition for every mutation.

~~~powershell
uv sync --locked
uv run --locked studio doctor
$name = 'RiverStudy'
$base = (uv run --locked studio project create $name | ConvertFrom-Json).head
$inputBrief = '{"schema":"brief/1.0","request":"Mixed cinematic score, quiet departure to hope","bars":16,"bpm":96,"seed":205,"contour":[0,1,3,2]}'
$plan = ($inputBrief | uv run --locked studio director brief $name --request-id brief1 --base $base | ConvertFrom-Json).revision
uv run --locked studio director inspect $name
$score = (uv run --locked studio director compose $name --choice 0 --draft --base $plan --request-id score1 | ConvertFrom-Json).revision
uv run --locked studio audio inventory $name
~~~

Only print after verifying the inventory, build, bank identities and rights. Use the approved local Phase 5 setup. On a provisioned machine, build the native workers with `studio audio build` and `studio director build-console` using the locked environment. The material here uses the original local mappings at 48 kHz. Regenerating binaries or changing a patch requires requalification. For the remaining commands use the actual project head, including after a restore.

~~~powershell
$print = uv run --locked studio audio render $name --base $score | ConvertFrom-Json
$mix = uv run --locked studio director produce $name --base $print --request-id mix1 | ConvertFrom-Json
uv run --locked studio director inspect $name
uv run --locked studio events list $name
~~~

### Decisions and feedback

- Inspect returns current revision, plan scopes and, when applicable, audit and candidate scopes. For a reviewed plan a human uses `studio director review NAME --base REV --scope SCOPE --decision approved` for the chosen digest before composing without `--draft`. Rejection uses `rejected`. Draft mode records a private choice. Source review still applies.
- Use `studio director suggest NAME --base REV --part Cello --first 5 --last 8 --goal softer`. Other goals are stronger, shorter and sustain. Inspect the proposed uniform dynamic and technique. Specialist passages with gestures or bols require a separate assessment. Send an explicit edit only after deciding what to change.
- For example, pipe `{"pid":"Cello","first":5,"last":8,"velocity":49,"technique":"normal"}` to `studio director feedback NAME --base REV --request-id edit1`. Reprint the returned revision with audio render and produce using a new key. Supply the prior Mix.json object's blend.graph on stdin with `--graph` for an identical mix recipe. Use `studio director compare NAME --before OLD --base NEW --first 5 --last 8` to compare compatible timelines. A suggestion has no write effect.
- Feedback validates part, bounds, notation, dynamic, control endpoints, patch compiler, score and screen again. Four edits per lineage are allowed. Restore or start a new deliberation at the limit. Existing master pointers clear on edit. Old prints remain for validation and stem reuse. New decisions bind to the new head. Use `studio revision restore NAME OLD --base HEAD` for an append-only rollback, followed by project validate. Retain both revisions and approval events.
- An operator can record timed listening with `studio director annotate NAME --base REV` and a JSON object on stdin. Specify role owner, engineer or player, integer firstFrame and exclusive lastFrame at 48 kHz, rating 1–5 and issue timing, tuning, balance, phrasing, noise, technique or none. Preserve signed raw panel returns separately. Release of a private candidate uses a human decision on its exact candidate scope, then `studio director export NAME --base REV`. The service rechecks grants, rights, current print, binding, outstanding technical requests, QC and file integrity. Public distribution requires separate clearance.

## External agents and execution

The [local host adapter](../../src/studio/direction_cli.py) accepts a service-issued Project handle, expected base, stable request key and a closed proposal. An adapter for Codex, Claude Code, Antigravity or another capable host supplies these through trusted code. Never bind arbitrary remote requests to the owner CLI. The caller determines the authenticated principal outside the payload. The host can supply a creative contour, form, emotional arc, ensemble and corrections. Local rules can work without model access.

```json
{"schema":"direction/1.0","operation":"brief","data":{"schema":"brief/1.0","request":"Hindustani study, quiet to hopeful","bars":16,"seed":824,"bpm":88,"contour":[0,2,1,3]}}
```

`host(p, base, key, payload)` permits only brief and feedback, returning a revision ID. A request to approve, launch code, read a URL or add an unknown field fails. The CLI takes the inner data on stdin, capped at 65,536 bytes. Use role-specific grants for reads, score writing and queue operations. Audio also requires WRITE_AUDIO and CONTROL_PLUGINS. Human identity and APPROVE_REVISION are separate. EXPORT_FILES is required to publish. No inbound network listener, shell tool or download path is exposed. Denial at this boundary does not isolate a process with native workstation access.

[Director](../../src/studio/director.py) checks typed fields, infers English keywords and stores the request digest. Human or host review is needed for unparsed constraints. One to four moods select an energy trajectory. Choose 4–64 bars in complete four-bar groups at 60–156 BPM, seed 0–2147483647 and optionally four scale steps in −3…3. Ambiguous Indian input needs an explicit tradition. Two plans expose opposing motif directions, space versus layering, section functions and a tonic cadence. Choices 0 and 1 have separate fingerprints. The Director evaluates quiet attacks and levels and can request changes. Its successful technical decision is ready for listening. Humans control approval.

[Delegation](../../src/studio/commission.py) and [production](../../src/studio/production.py) implement a single-slot dependency graph. The executive job accounts for 21 roles. Fourteen roles ran on LanternRiver. Picture spotting, sound design, both Foley roles, dialogue editing, physical recording and spatial direction each have a recorded skip reason. See [task inputs, results and accountable reviewers](../validation/PHASE_6_ACCEPTANCE.json). Review assignment does not imply someone reviewed a job.

The queue reserves Director jobs by actor and request. Requests bind to an input digest, 1–48 letters, digits, underscores or hyphens for the key, and at most 32 jobs. A matching retry returns the saved result. Conflicting reuse, stale writes and cycles fail. Worker or lease failures permit at most two retries. Leases expire after 90 s for Director jobs. Resume interrupted work with the same key and input after expiry. Validation failures cancel the offending job. Outbox records carry job identifiers, digests and roles. Read the recorded direction, mix and native state events for future playback. A scheduled MIDI event is distinct from an applied sample action. Never invent missing instrument or live telemetry.

The optional local provider receives only a prompt, a 512-token request and a 15 s deadline. Registration requires an operator-reviewed digest. The adapter rejects late or oversized replies above 4,096 bytes. The trusted provider must enforce runtime limits and isolation itself. Only a test double ran. This session used Codex as the external creative host to author the [briefs and contours](../../tests/phase6_briefs.json), choose plans and specify the cello edit. Research, arrangement, players and QC execute deterministic code. No autonomous model agents or separate integrations with Claude Code or Antigravity were tested.

## Musical research and style

[Observations](../../src/studio/style.py) support up to eight separately identified, dated annotations about a director, composer, genre, tradition or production. A source has id, subject, permission (owned or approved-analysis), observed ISO date, bpm, instrument tags and equal-length pitches, ticks and velocities of 8–512 notes. Use consistent tick units. Store source rights and original authorizations privately against the source ID and digest. No automatic catalogue lookup or identity inference occurs.

The operator checks the exact JSON array and approves `sources:` followed by `studio.score.fingerprint(array)` on the plan revision. Supply that array to review on stdin for this scope and to compose with `--sources`. Retained observations include register, pitch classes, mean motion, timing, intensity, instruments and fingerprints. The style record adds the brief’s tempo, narrative, orchestration, tonal language, texture, arrangement, production and explicit uncertainty. Step size can guide contour, durations guide subdivision and intensity biases velocity within ±8. Single-line observations cannot establish polyphonic harmony, characteristic orchestration or authorship.

Screening indexes consecutive eight-note intervals and relative durations per voice across bar lines. Transposition survives hashing, rhythmic similarity is advisory. With any sources, inspect the audit and resolve each flag and permission before an operator approves the exact originality scope. Reject unresolved cases. Revisions require fresh disposition. The four productions use original rules and no external musical references. Empty reference sets prove nothing about worldwide uniqueness.

## Composition and arrangement

[Arrangement](../../src/studio/arranger.py) develops the seed through contour changes, reversed inversion, displaced entry, altered subdivision, a contrasting middle and a tonic close. The answer line responds to lead motion. Classical and contemporary here describe two progression templates. Western writing uses A minor, a raised dominant third, nearest triad inversions and a bass anchor. Countermotion is a bounded two-line technique. There is no general counterpoint solver.

Hindustani studies use C as Sa with Re, Ga, Pa and Dha, a 16-beat Tintal pattern in four groups, sam emphasis, quieter third division and a descending Ga–Re–Sa close. Carnatic studies use Sa, Ri, Ga, Pa and Ni, a 4+2+2 Adi cycle, Pa–Ni–upper Sa and a descent to Sa. The mixed cue uses the Hindustani scaffold with alternating leads, sustained support and Western colors. These restricted studies draw on [Bhupali notes](https://warp.whistlingwoods.net/docs/coursenotes/Notes-RaagBhupali_Bhoop.pdf), [Hamsadhwani](https://karunattu.com/ragas/Hamsadhwani), [tabla vocabulary](https://prakashcollective.com/music/tabla/) and [cycle reference](https://panyam.github.io/notations/reference/cycles/). Equal-tempered pitch, contour and accents cannot establish idiom. Regional profiles, gharana or bani detail, extensive improvisation, calibrated microtonal nuance and comprehensive gamaka grammar remain unsupported.

The canonical Score IR contains rational note positions, durations, tempo, meter, tonic, tala, phrases and performance curves. This generator writes a steady four-quarter grid and one tempo. It leaves the existing mapping infrastructure intact. MIDI and MusicXML are projections with individual loss reports. Reopen the canonical score for editing.

## Virtual musicians and expression

[Player registration](../../src/studio/players.py) maps a trusted profile name to a capacity, limitations and a strategy. A new backend needs qualified mappings, verified sources, compiled controls and regression evidence before registration. The strategy receives the bar and a note builder. It cannot pass an arbitrary plugin request. Capability records include current patch hash, pitch bounds, controls, techniques, nominal A440 reference and bend range.

| Player | Execution and limit |
|---|---|
| Piano | Rolled chord tones and released CC64. Four symbolic voices and a 12-semitone hand-span check. No piano sample acknowledgement |
| Violin | Alternating lead, sustained notes, small centered bend oscillation and expression. Sample vibrato can already be present. No recorded legato transitions |
| Cello | Two-note answers and a bow gate up to four beats. Recheck tuning under Q3 |
| Bass | Root and shortened fifth, pizzicato mapping. Q3 applies |
| Percussion | Single marimba strikes and offbeat answers with a fixed mallet |
| Synth | Sustained drone and filter movement, one line |
| Tabla | Stroke vocabulary, cycle placement, spacing, accents and selected CC1 modulation. Modal model without measured finger force |
| Veena | Swara-constrained plucks with bounded meend or oscillatory gamaka ending at center. Fixed attack and ±2-semitone bend envelope |

The conductor shares a seeded 1–4/240 beat displacement on internal entries. Preserve downbeats, bols and note ends. CC11 shapes attacks, sustain and release. Shortened gates rescale curve positions. Use the Phase 4 compiler to check isolated channels and controller cleanup and the selected R08 compiler to validate the actual mapping. Optional monophonic breath and bow budgets use tempo-derived sample positions, a supplied maximum and recovery time. There is no acoustic wind player. Continuous phrasing and synthetic gesture curves remain approximations.

## Stereo print and recovery

The [console](../../src/studio/console.py) validates console/1.0 and passes only numeric controls to the [C++20 worker](../../src/studio/console.cpp). One to eight aligned stereo float stems feed Foreground or Bed with balance, 2–128 strictly increasing gain points spanning the print and pre/post room sends. A dry input controls attenuation of one bus. Four damped delay lines form the Room return. Processing alignment is zero latency, with intentional room reflections. Sum the three printed buses for the linear Premaster null. Dry inputs alone cannot null a processed mix.

[Listening](../../src/studio/listening.py) measures reference loudness and checks each scheduled attack up to 400 ms. [Comparison](../../src/studio/critique.py) tests aligned revisions in 4,800-frame windows. A known reference is essential for polarity and ±64-frame lag estimates. [Broadcast-stereo-48/1.0](../../src/studio/mastering.py) uses 18 Hz high-pass filtering, integrated trim, conditional oversampled limiting, triangular dither and stereo PCM24. Check the readback independently with FFprobe, wave and the pinned FFmpeg meter. This is the only qualified candidate profile. The reference mixes required no limiting.

Existing projects reopen without backfilled briefs. New event and worker kinds extend the existing contracts. Only reserved services can write music, direction.* and master.*. Keep older software on pre-change copies. On missing assets, worker quarantine or readback failure retain the last verified revision, fix the exact dependency and recheck the affected job. Restore a prior verified snapshot if needed. Never publish a partial output or reuse approval on a restored head.
