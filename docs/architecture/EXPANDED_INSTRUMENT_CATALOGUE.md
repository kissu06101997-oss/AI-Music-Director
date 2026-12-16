# Phase 6B | candidate capability catalogue

Each row specifies a different **proposed** player or processor. Combine it with family rules below and the [state contracts](../implementation/INSTRUMENT_CAPABILITY_CONTRACTS.md). No row grants availability. Only the eight [previous mappings](PHASE_5_ACOUSTICS.md) have scoped production evidence. The 18 [regional percussion profiles](../research/INDIAN_REGIONAL_INSTRUMENT_RESEARCH.md) are the first section of this catalogue, including distinct Dappu, parai and thappu entries.

Numbers are deliberately narrow proposed sounding MIDI test windows and simultaneous attack budgets per player or patch. They are neither full acoustic ranges nor vendor specifications. Use C4 = 60 and A4 = 440 as test references, with separate written transposition, measured tuning and tonic-relative scales. “Fit” means measured specimen or recorded performer range is mandatory before use. U means unpitched with modal tuning still measured. Count release tails separately. S uses licensed recordings with velocity layers, alternating attacks and release where available. M means fitted modes or physical model. P is procedural. H combines methods. Each profile needs its own control-to-sound test and rejection case.

Evidence for instrument families includes the [Philharmonia instrument guide](https://philharmonia.co.uk/resources/instruments/), [harp](https://philharmonia.co.uk/resources/instruments/harp/), [timpani](https://philharmonia.co.uk/resources/instruments/timpani/), [trombone](https://philharmonia.co.uk/resources/instruments/trombone/), [Met overview](https://www.metmuseum.org/it/essays/musical-instruments-of-the-indian-subcontinent), the [existing catalogue](INSTRUMENT_CAPABILITY_CATALOGUE.md) and regional sources. All implementation choices, limits and listening tasks are design hypotheses.

## Cinematic percussion

Measure shell or resonator dimensions, membrane tension and material or metal/wood thickness, mount, mallet mass, radial and angular contact, hand recovery and tail per specimen. Compare soft vs forceful, open vs deliberately damped hits at center and edge where applicable. Limit struck overlap to the named implement budget. Keep trailing resonances until actual damp events.

| Instrument | Window / attacks | Model, technique and verification |
|---|---|---|
| Taiko | U / 2 | H stretched hide barrel on stand, bachi center vs rim and body stance. Test alternate-hand rolls and group cues |
| Timpani | 40–55 / 2 | H bowl and tensioned membrane. Two soft mallets, edge roll, pedal glide. Verify tuning range per kettle and pedal travel time |
| Gran cassa | U / 2 | S Italian score role for large bass drum. Soft beater swell, hand stop, suspended shell. Resolve possible alias against actual concert drum |
| Concert bass drum | U / 2 | H double membrane and air coupling. Off-center single, roll and choke. Verify second-head response, avoid counting alias twice |
| Snare | U / 2 | H wire rattle and dual heads. Center, rimshot, buzz roll, wires off. Check rebound and snare bleed |
| Tom-toms | U / 2 | S graded shell and head sizes. Sticks around pitched set, rim choke. Limit traverse speed |
| Drum kit | U / 4 limbs | H kick pedal, hand snare, cymbals, hi-hat aperture. Test foot occupancy, flams and choke exclusivity |
| Cymbals | U / 2 | S flexing pair or suspended plate. Bell, edge wash, crash and hand stop. Reserve both hands for clash |
| Gong | Fit / 2 | H include boss and tuned pitch only where present. Mallet location, beating, damped resonance |
| Tam-tam | U / 2 | S suspended plate, soft priming and slow bloom. Verify low-energy start and spreading partials |
| Tension drums | Fit / 1 | M cord-tension membrane, squeeze and stick coordination. Test glide while resonating |
| Frame drums | U / 2 | M shallow hoop, support hand, finger roll and rim damping. Require a named regional variant for cultural claims |
| Shakers | U / 1 per hand | P particulate impacts. Directional acceleration and stop inertia. Test unequal forward and backward transients |
| Marimba | 60–84 / 2 | S tuned wood bars and tubes. Soft/hard mallets, rolls and dead strokes. Enforce reach |
| Xylophone | 65–91 / 2 | S hard bar attack and short decay, rising register and octave notation check |
| Vibraphone | 53–89 / 4 | H metal bars, pedal dampers and motor tremolo. Verify independent mallet damping |
| Tubular bells | 60–77 / 2 | S suspended tubes, hammer attack and pedal cut. Check access and overlapping tails |
| Triangle | U / 2 | H steel rod, suspended beater roll and finger stop. Reject simultaneous free ring and held mute |

## Brass and winds

One primary pitch per player, measured breath pool, recovery gap and register-dependent attack. Map airflow to tone and brightness, tongue to onset and release to air/noise decay. S for attacks, transitions and releases. M for bore and exciter when calibrated. Sections assign seats, stagger breath and articulations independently and test unison against chords. No duplicated solo presented as a recorded ensemble.

| Instrument | Window | Proposed distinctive behavior and constraint |
|---|---|---|
| Trumpet | 58–79 | H lip and cylindrical tube, valves, tongue, mute, fall. Test slur vs repeated attack |
| Trombone | 43–65 | H moving slide, partial choice and tongued/gliss distinction. Verify distance and time |
| Bass trombone | 34–55 | S larger bore, valves plus slide. Budget low blasts and recovery independently |
| French horn | 41–69 | H coiled tube, hand-in-bell color and stopped attack. Test partial leaps |
| Tuba | 29–50 | S low conical resonance, valves and slower attack. Test airflow on repeated bass notes |
| Euphonium | 40–65 | S conical lyrical line, valve slur, vibrato depth and release taper |
| Regional brass, kombu study | Fit | H curved natural horn, practitioner-specified partial calls and breath resets. No chromatic valve assumptions |
| Flute | 60–86 | H air jet and keys, breath noise, tonguing, overblow, low dynamic floor |
| Piccolo | 74–96 | S short bore, bright high attack. Check written octave, loudness and upper-register strain |
| Clarinet | 50–82 | H single reed, register key and break crossings. Confirm fingering transition cost |
| Oboe | 59–81 | S double reed, narrow bore, attack pressure and vibrato. Allow exhalation breaks |
| Bassoon | 34–65 | S folded bore, double reed and thumb keys. Exposed staccato and low response delay |
| Saxophone, alto | 50–77 | H conical single reed, subtone, growl and keyed bends. Verify transposition and embouchure limits |
| Bansuri | Fit | M bamboo transverse flute. Half-hole slides, breath and tonic-specific reach. Verify direction and pitch |
| Shehnai | Fit | H reed, finger holes and flared bell. Ornament speed, reed transitions and rests |
| Nadaswaram | Fit | H long conical reed pipe. Fingering, pressure contours, gamaka and thavil cues. Continuous air only if demonstrated |

## Strings

Measure open tuning, bridge/body coupling and damping. Samples supply attack and transition families. Preserve release and sympathetic tails. For bows keep string, hand position, direction, pressure, contact point and remaining travel. For plucks track hand occupancy, string, excitation and damping separately.

| Instrument | Window / attacks | Mechanism, expression and boundary |
|---|---|---|
| Violin | 55–88 / 1 | S bowed four-string line. Legato speed, détaché, spiccato, pizzicato. Validate crossings |
| Viola | 48–76 / 1 | S lower string set, slower dark attack, alto clef. Verify C-string response |
| Cello | 36–69 / 1 | S bow changes, thumb-position reach, slides, vibrato. Separate solo from section |
| Double bass | 28–55 / 1 | H long strings, pizzicato decay vs arco sustain. Check octave and shift time |
| Harp | 36–91 / 8 | H plucked strings, seven pedal states and hand damping. Verify gliss spelling and retune time |
| Acoustic guitar | 40–76 / 6 | H body and fret resonance, pick/strum offsets, open strings and palm mute. Enforce chord shape |
| Electric guitar | 40–81 / 6 | H pickup, amp and string bend. Isolate bent string, control feedback and muting |
| Bass guitar | 28–55 / 2 | H finger, pick, slap and dead note. Check fret reach and alternating attacks |
| Veena | Fit / 2 | H pluck, curved fret pull and bridge interaction. Verify bend depth, drones and return |
| Sitar | Fit / 2 | H movable frets, mizrab direction, sympathetic and jawari response. Validate lateral meend |
| Sarod | Fit / 2 | H fretless metal fingerboard, nail stop and pick. Check slide noise and decay |
| Santoor | Fit / 2 | S string courses and paired beaters. Verify strike location and course-to-course travel |
| Sarangi | Fit / 1 | H bowed gut and sympathetic strings. Continuous stopping, bow reset, resonance coupling |
| Esraj | Fit / 1 | H bowed fretted strings and sympathetic bank. Verify sustained ornament and bow force |
| Tanpura | Fit / 1 | H open strings, cyclic pluck spacing and bridge buzz. Preserve overlapping decay, reject melodic stops |
| Regional lute, ektara study | Fit / 1 | M single string and resonator. Measure pressure modulation on selected flexible-neck variant |

## Keys

| Instrument | Window / attacks | Mechanism and required control test |
|---|---|---|
| Grand piano | 21–108 / 10 | H horizontal hammer, dampers and coupled strings. Repetition, half-pedal and sympathetic decay |
| Upright piano | 21–108 / 10 | S vertical action and dampers. Test retrigger, key release and binary sustain independently |
| Electric piano | 36–96 / 10 | H tine or reed and pickup. Check hard-strike bark, tremolo and release noise |
| Organ | Fit / 10 plus feet | P selected tonewheel design, drawbars, rotary speed and key click. Verify registration and legato percussion reset |
| Harmonium | Fit / 5 | H free reeds and bellows. One hand pumps, pressure shared, stops and couplers. Reject independent pitch wheel |
| Harpsichord | 41–89 / 10 | S jack and plectrum attack, register and key release. Restrict hammer-like velocity scaling |
| Celesta | 60–96 / 10 | S hammer, metal plate and resonator. Test damper pedal and sounding octave |
| Tape replay keyboard | Fit / 10 | H cleared recordings, finite tape duration, rewind, flutter. No proprietary tape set assumed |

## Electronic and hybrid instruments

Default proposed test window 36–84 / eight voices unless overridden. Use Hz, normalized velocity, attack and release in ms, named tuning and explicit voice policy. Bound alias energy, peak, feedback, automation slew, seed and release. A patch is a distinct versioned profile.

| Instrument | Generator, state and failure test |
|---|---|
| Analog | External voltage oscillator, filter and amplifier. Measure drift and control calibration, block without authorized hardware |
| Virtual analog | P band-limited oscillators and nonlinear filter, pulse width and resonance. Sweep for aliasing |
| FM | P operators with ratios, index envelopes and bounded feedback. Test sideband folding |
| Wavetable | P multiresolution cycles, position and warp smoothing. Reject unknown table rights |
| Additive | P time-varying partials and phases, cap count by Nyquist and CPU |
| Subtractive | P oscillator/noise mix, filter envelope, cutoff and drive. Check resonance and DC |
| Granular | H cleared source, density, grain window, jitter and freeze. Limit concurrent grains and seeks |
| Physical modelling | M exciter and resonator, stiffness, loss, contact and boundary conditions. Check stability at extremes |
| Modular | P reviewed graph, ports and clock, attenuators and explicit delay. Reject algebraic loops and scripts |
| Drum machine | U / 8 pads. P kick sweep, noise snare, hat choke, swing and accent. Check repeat and cancellation |
| Sub-bass | 24–48 / 1. P phase reset, glide, saturation and note priority. Check mono summation and release clicks |
| Sampler | Fit / 16. S key zones, round robin, looping, releases and streaming. Reject missing layers |
| Hybrid | Fit / 4. H phase-aligned sample and oscillator with crossfade. Check latency and cancellation |

## Voice and musical effects

Voice range comes from each consenting adult singer, one line per performer. Keep natural vibrato, syllable attack and breaths. Use S with explicit permitted purpose and expiry. No cloning. For musical effects use U or a measured root, one event per lane with independent bounded tails, deterministic reset and placement.

| Profile | Specific control and limit |
|---|---|
| Male choir section | Fit recorded low/high subgroups, vowel and consonant release. Check staggered breathing and divisi |
| Female choir section | Fit recorded subgroups, register transitions, vowel balance, consonant spread and release. Never infer range from label |
| Ensemble texture | Distinct takes and room decays, density and timing scatter. Check correlated doubles |
| Wordless solo | Vowel morphs and continuous breath. No phoneme reconstruction outside consent |
| Crowd chants | Approved original words, stress grid, group response and gaps. Verify releases for everyone |
| Rhythmic vocal phrase | Language-specific syllable onset, aspiration and pitch. Verify pronunciation and breath |
| Cinematic vocal effect | Approved nonverbal exclamation, transformation amount and cut. Check transformation permission |
| Layered group shout | Independent takes, onset spread and natural decay. Ensure peak headroom |
| Impact | H transient plus low resonator, hit alignment and controlled decay |
| Riser | P pitch or spectral ascent, duration and peak bound, land exactly at anchor |
| Downlifter | P falling cutoff and pitch tail, floor frequency and fade |
| Whoosh | P moving noise band, width and pass-by envelope. No picture synchronization here |
| Drone | P tonal root, beating rate, slow attack, held resonance and release budget |
| Pulse | P sideband or amplitude rhythm, rate division, reset and gate smoothing |
| Atmosphere | P filtered noise and partial cloud, density and loop continuity |
| Rhythmic effect | P gated texture, sync ratio, step probability and deterministic seed |
| Cinematic transition | H cleared reversed attack plus tonal decay, bounded pre-roll and landing |
| Acoustic-electronic layer | H body impulse and synthetic sustain, polarity and time alignment. Keep separable stems |

## Existing station priorities

Retain measured [L1–L2 assignments](../validation/PHASE_5_ACOUSTIC_FIDELITY.md). The proposed windows above never expand an adapter automatically.

| Current mapping | Current constraint → next controlled comparison |
|---|---|
| Piano 21–108 L2 | Upright binary pedal, no applied sample telemetry → verify release and half-pedal sources and instrumented state |
| Violin 55–71 L2 | Two vibrato roots → compare non-vibrato, recorded legato and bow changes before layering bends |
| Cello 44–63 L2 | Section, +10.63 cents at tested key → estimate stable windows separately from vibrato and reprint across zones |
| Bass 28–44 L2 | Pizzicato, −7.30 cents → compare independent takes and decay windows. Add arco separately |
| Marimba 67–83 L1 | Limited hard strikes → record three forces, alternating mallets and damping before claiming new behavior |
| Synth 36–84 L2 | One restricted design → rate sweeps, alias, envelope and automation continuity checks |
| Tabla 48–72 L2 | Modal bol approximation → pressure trajectories, coupled strokes and real held-out comparison |
| Veena 43–83 L2 | Fixed pluck and limited bend → string-specific attacks, jawari and measured ornaments with independent endpoint tests |
