# Cinematic projects | operator guide and implementation record

D18 development scope covers private offline music. Keep source decisions and review material local. Prefer a new project to editing a benchmark. Run from the checkout on the reviewed station.

## Make and inspect a draft

In PowerShell with the existing Python 3.14.4, jsonschema, NumPy 2.4.2 and approved FFmpeg tools, use a fresh name. The three synthetic voices below require no sampler download.

```powershell
$env:PYTHONPATH = "src"
python -m studio.cli project create FirstScene
$req = '{"schema":"cinema/1.0","text":"Powerful hero entrance at 144 bpm with a pause","bars":16,"seed":710,"instruments":["Kick","Lead","Sub"]}'
```

Supply the returned head as BASE and each successive revision as NEXT. The local CLI assumes the operator owns the project. Never expose it over a network.

```powershell
python -m studio.cli cinema compose FirstScene --base BASE --request-id idea --choice 0 $req
python -m studio.cli cinema inspect FirstScene --base NEXT
python -m studio.cli cinema render FirstScene --base NEXT --request-id dry
python -m studio.cli cinema revise FirstScene --base PRINT --request-id trim S02 9 10 -7 "Make room for the return"
python -m studio.cli cinema render FirstScene --base EDIT --request-id revised
```

Read the digest at master.cinema in the project blobs directory. Its master field locates the private 24-bit WAV. Only use the trusted local service with an unrestricted authorized project grant. Use the revision restore command with current and target IDs to recover the earlier state. The full benchmark packages have ordinary file names for listening.

## Advanced musical intelligence

[Brief and planning](../../src/studio/cine_plan.py) uses a closed versioned request, bounded English terms or an explicit intent, optional tempo, energy, scale, descriptors, instrumentation and four-bar units. Unrecognized intent requires clarification. Style research uses the repository studies and optional approved symbolic observations through the Python service. The host can supply original abstract constraints. The rules use step size and dynamics, seed different contour and accent patterns, assign harmonic rates, shift entries, shape a tension arc and vary motif, harmony and response over the timeline. A new musical practice requires reviewed vocabulary, range and tests. This is a finite set of generators with editable data. It does not infer arbitrary natural language, learn a composer's catalogue or establish originality.

Use the [21-role registry](../../src/studio/director.py) and [draft service](../../src/studio/cinema.py). The Chief receives the bounded brief. Family supervisors group seats. Each family task writes independent player lines with register, hand, duration and recovery limits. Fourteen distinct roles have completed operations in the benchmark ledgers. Spotting, standalone sound design, two Foley roles, dialogue, live recording and spatial direction skip. Effects here are played instruments. A host can propose choices. These runs used deterministic rules, alternating plan selection by fixture index, local audio workers and technical checks. Neither plan was chosen by an independent model or a human reviewer. The reference screen compares eight-note interval windows with supplied material. No external reference melodies entered these productions. Reference-bearing sessions require scoped source consent before observation and current originality approval before printing. A flagged passage blocks reopening for audio. Shorter quotations and style confusion still require people.

## Instrument and player matrix

The [machine registry and implementation matrix](../validation/PHASE_6B_INSTRUMENTS.json) includes the 107 catalogue rows, study crosswalk, 62 executable bindings, technique trials and player limits. Fifty rows link to partial studies and 57 lack a mapped study. Names like FM denote an example of a technique, without implying full synthesis architecture. Multiple presets and rhythm roles use common DSP. There are 23 sampled mappings, 14 modal studies and 25 synthesis mappings. Forty-eight unique mappings sounded in the primary productions. Keep [the earlier eight](../validation/R08_PHASE6B.json) separate. Neither related names nor reused sample sources count twice toward qualification.

Each [capability](../../src/studio/cine_voices.py) supplies an allowlisted ID, effectors, MIDI window, tuning target, one gated note per seat with release overlap, technique whitelist, controls and rights. Each musician checks the matching binding fingerprint and creates contacts. No unattended plugin, code from the brief or model weights. The earliest effective sample is a scheduled contact, not a claim that the acoustic waveform peaks then. Each new study is conservatively L1. No L3–L5 claims. The instrument trials record norm, first threshold crossing and release frame per dynamic. Ranges are engineering windows. They are not instrument maxima.

### Regional percussion and Indian melodic studies

[Modal excitation](../../src/studio/cine_dsp.py) uses different fundamentals, ratios, contact radii, attack noise, damping and tail settings. Dappu body, cut and stop use a heavy/light hypothesis. Parai and Chenda exercise different stick patterns. Thavil and Dhol change response by effector. Dholak has bass, open and slap. Mridangam explores ring damping, Ghatam a mouth resonance, Kanjira modulated pressure and jingle noise, Urumi a friction gesture, and Tabla compound strokes and a bol cycle. Some labels share an excitation equation and differ through position or damping. Hand labels do not prove correct biomechanics. No parameters were fitted to a verified performer. Never substitute these for authenticated local practice.

Veena uses a synthetic pluck and bend trajectories. T11 studies C as Sa, C D E G A and the reverse with Tintal. T12 studies C D E G B and the reverse over Adi. Subdivision and cadence figures are provisional. Tala tags, a scale and an oscillator bend cannot demonstrate raga grammar, tonic accuracy, gamaka quality or a player's approval.

### Cinematic orchestration and electronic production

The sampler verifies zone digests and performs root selection, finite resampling and velocity-dependent blend or cycling where the measured bank provides alternatives. Section strings include short, sustained, tremolo and pizzicato sources. Brass and principal winds use long/short layers. Concert bass drum, snare, timpani, tubular bells, crash, harp and upright have narrower vocabularies. A second violin line is its own voice, not a new recorded player. No seamless transition library, full divisi recording, proven marcato, independent release samples or full pedal model. Sparse zones, pitch shifts, ensemble samples and envelope tails limit realism.

Synthetic voices include swept kick, sub, harmonic bass, FM lead, pads, arpeggios, drive, gates, time-varying harmonic rolloff, noise motion, riser, swell, drop and impact. BassGuitar includes a lossy fractional delay loop. Vowel is a harmonic formant approximation. There is no recorded human choir or voice cloning. No mandatory paid service, model or hosted inference.

## Editable rendering and state

[Score writer](../../src/studio/cine_score.py) retains rational positions and the authoritative Score IR. One MIDI file carries up to 12 seats on a dedicated destination. Never merge the ports onto one receiving channel set. See each Projection.json for export and readback limitations. Staff notation, MIDI and dry WAV alone omit session-specific contacts, audio processing, permissions and control details. The score and companion records remain authoritative. Prior style migration creates an archival copy, with unknown rights and timing requiring review.

[Preliminary stereo](../../src/studio/cine_mix.py) prints mono 16-bit dry stems, family stereo float buses and a separate Room return at 48 kHz. Sum every bus including Room exactly once for the floating Reference. The kick envelope attenuates eligible bass voices. A pre-pause taper drains sends and the final filter. Master adds 18 Hz high-pass, loudness adjustment, conditional peak limiting and 24-bit dither. The linear residual is measured before that chain. This is a private listening master. Stems carry 4 seconds of drain. The offline dropout field accounts for a contiguous scheduled buffer, not device monitoring.

Seat reuse checks version, NumPy version, binding, events, duration, pauses and audio hash. Review changes to DSP and bump its cache version whenever sound changes. Recompute the entire bus and master graph after a changed seat. Cancellations leave the prior head, with possible unreferenced local blobs. Active project storage is required for nested blobs. General archive export is not a qualified portable transfer for cinema sessions. Preserve the complete project directory, bank and private package.

[Replay](../../src/studio/cine_replay.py) orders actual applied contact and release frames, checks the seat and source and reconstructs held state after seek. Controls and effectors refer to the immutable per-seat ledger by ordinal. Bow direction, embouchure, keyboard mechanics, pedals, switch motion and unmeasured body poses must remain unknown unless implemented and verified. No Three.js client, device synchronization or visible R24 claim. Keep the future web DAW, React Three Fiber studio, host-neutral agent integration, film and sound post, professional mix and mastering, immersive audio and optional licensed Atmos paths separate.

## Listening workflow

Open renders/Cinema/Listen. Each T-number directory has index.json, original and revised subdirectories. T-number with suffix B holds the independently generated alternative. Read Session, Direction, Score, Bindings, Contacts, Applied, Ledger, Projection, Analysis, Evaluation and Files JSON beside the MIDI, MusicXML and WAVs. The editable project is in sessions/Cinema under the corresponding ID. A revision lowers the most energetic dry seat around its middle phrase, except T01's targeted roll. This is a testable correction proposal. Human preference remains open.

Use Blind for the 18 randomized pairs. Keep PrivateKey.json and PrivateHooks.json from participants. Collect unprompted descriptions first. Log role, timestamp, file digest, frame range, score per dimension and critical findings before revealing the brief. Present Hooks after distraction to five listeners per selected cue. The task compares the transformed eight-attack lead with three permutations. Preserve the [panel thresholds](../validation/PHASE_6B_BENCHMARK_SPECIFICATION.md) and [performer and engineering requirements](../validation/PHASE_6B_ACCEPTANCE_CRITERIA.md). No fabricated votes or inferred consent. Compare the T01 original Reference with T01/NoRise.wav at unchanged monitor gain.
