# Acoustic fidelity and evidence levels

These are internal engineering milestones. L1 requires repeatable playable sound. L2 adds instrument-specific behaviour and control. L3 requires validation against matched, cleared recordings over the claimed range. L4 adds qualified player review. L5 adds synchronized geometry, contacts and interaction verified against the acoustic state. Levels accumulate. No instrument reaches L3. Synth concerns the specified electronic design. No acoustic instrument is implied by its name.

## Measured matrix

[Measurements](PHASE_5_ACOUSTIC_MEASUREMENTS.json) use original 48 kHz isolated float prints, decoded to mono. The range is allowed sounding MIDI. The pitch column is a screening estimate in cents on the indicated MIDI key at A4 = 440 Hz. Dynamics are RMS change in dB between velocities 42 and 110 over 1.5 seconds. Attack is the first 1 ms window at 10% of maximum RMS in the first 500 ms. Decay compares 250–500 ms with 1000–1250 ms in dB. Negative values indicate a swell. End is the last ms above −80 dBFS relative to gate close. Each study schedules three overlapping voices. The independent piano channel budget is 15, native voice budget 64. Only synth was stressed to 64. All support velocity and CC11. Each CC11 removal changed PCM, each unmodified repeat matched and every last second reached the −200 dB analysis floor.

| Instrument | Level | Range | Key / cents | Dynamics | Attack ms | Decay | End ms |
|---|---|---|---|---|---|---|---|
| Piano | L2 | 21–108 | 69 / −3.40 | 16.70 | 3 | 18.48 | +89 |
| Violin | L2 | 55–71 | 64 / −0.47 | 8.36 | 17 | −3.27 | +323 |
| Cello | L2 | 44–63 | 50 / +10.63 | 8.36 | 35 | −6.06 | +317 |
| Bass | L2 | 28–44 | 36 / −7.30 | 8.36 | 5 | 12.70 | +91 |
| Marimba (Percussion) | L1 | 67–83 | 72 / +4.51 | 8.36 | 5 | 21.00 | −35 |
| Synth | L2 | 36–84 | 69 / 0.00 | 8.37 | 1 | 0.20 | +499 |
| Tabla | L2 | 48–72 | 57 / 0.00 | 8.55 | 0 | 32.57 | −247 |
| Veena | L2 | 43–83 | 57 / −0.09 | 9.61 | 0 | 8.24 | +226 |

The screen interpolates a local FFT maximum in 0.89–1.12 times expected frequency over the middle 500 ms. Vibrato, decaying or missing fundamentals, neighbouring modes and a louder second partial can bias it. Bass and cello exceed ±5 cents here. Bass 36 improved from −38.73 with +30 cents of zone compensation. Violin 64 improved from +5.54 with −6 cents. No change to notated pitch. Repeat over independent takes and pitches before further correction. The calibrated synth test uses crossings and five held bend anchors. It remains the stable reference. The broader probes store six relative partials, centroid, high-band energy, five short dominant-frequency windows, overlap and transition levels, and the difference between technique and standard notes. Dominant frequency can change partial. An energy difference alone cannot prove natural phrasing, tuning over a full range, or correct mechanics. Piano and marimba repeat the normal action. Violin tenuto uses a sustained gate with no dedicated layer.

## Playback and improvements

| Patch | Current behaviour | Missing behaviour and suggested next test |
|---|---|---|
| Piano | FreePats Upright KW small via external FluidSynth, normal, bend and CC64. Recorded decay and pedal hold | Audit layers and key-up samples. Compare repeated notes, half-pedal, damper and sympathetic resonance against matched dry recordings |
| Violin | VSCO solo vibrato 57/64, normal, tenuto and bend. Sample carries bow and body | Obtain non-vibrato and separated bow directions, recorded interval legato and varied attacks. Verify vibrato depth independently |
| Cello | VSCO section vibrato 50/57, normal, tenuto, accent via stronger layer and envelope, bend | No independent strings or bow contact. Check tuning distributions and crossfade phase, portamento and attack transitions |
| Bass | VSCO pizzicato 31/36/40, natural string/body decay, short gate for staccato | One attack per zone. Compare round robins, muted and arco material, measured release noises and open-string decay |
| Marimba | VSCO strikes 72/79, normal action, fixed mallet, recorded bar and tube decay | No mallet hardness or resonator interaction control. Record velocity layers, alternate hands, rolls and damped hits |
| Synth | Four harmonics, envelope, CC1 low-pass, accent, short and sustained gates, bend and bright preset | Fixed topology and filter response. Compare alias energy on high bends and automation steps, then test alternate filters |
| Tabla | Paired modal strikes, bol selection, velocity colour and CC1 pressure | Approximate membrane and position. Measure stroke families with players and pressure traces |
| Veena | Dispersive modes, bridge and board, bend, gamaka, meend, bright setting | Fixed pluck point and approximate drone. Measure string-specific responses, fret pulls and phrase contours |

The four native PCM patches interpolate the nearest eligible source, change playback speed with pitch and taper finite ends. Large transpositions also move body resonances and vibrato rate. No invented sustain beyond the recording. Prefer additional cleared CC0 zones or owner-recorded takes. Test deterministic seeded alternation, velocity layers, equal-power transitions after phase checks, key-up releases and matched loop seams only on steady sustains. Avoid looping percussive transients. Compare [SFZ release triggers](https://sfzformat.com/opcodes/trigger/) and [sfizz](https://github.com/sfztools/sfizz) in a separate licensed trial before adopting any engine. Preserve the [bank hashes](../../src/studio/bank.json) and original recordings.

## Tabla

The [stroke vocabulary](https://bkrtc.org/book.php?s=tabla) and [bayan acoustics](https://www.sciencedirect.com/science/article/abs/pii/S0003682X25000088) motivate separate excitation and damping. Syahi is nonuniform mass loading. Here it is approximated by chosen modal ratios 1, 2.008, 3.019 and 4.13 on the tuned dayan. Na emphasizes rim modes, Tin an open treble, Tun the central fundamental. Ta and Te use different closed damping in this mapping. Bol meanings vary across schools. Ge excites open low bayan and Ke closes it. Dha combines rim and open bass, Dhin open treble and bass. The bass fundamental starts from 0.36 times the note frequency with transient and hand-pressure terms. CC1 adds independent simulated pressure on the bass component. Velocity affects high modes and strike noise. No continuous contact-position solver or measured finger forces.

At 18 s the isolated Dha early-to-late 100 ms level difference over 500 ms changed from 20.68 to 13.27 dB against 12.49 in the [reference](https://freesound.org/people/subodh3012/sounds/345581/). Dominant peak 83.13 versus 91.92 Hz and centroid 272 versus 1233 Hz show unresolved differences. The nine adjacent 250 ms windows include decays from neighbours. Obtain isolated hits, paired strokes and pressure sweeps on the same tuned pair for a controlled comparison.

## Saraswati veena

[Bridge research](https://www.extrica.com/article/21712) and [construction and vibration study](https://raiithold.iith.ac.in/1812/1/ME13M1002.pdf) motivate modelling a fretted string driving a broad bridge and resonating body. Sixteen dispersive modes at most, a fixed sinusoidal pluck weighting, stiffness, velocity-dependent partial damping, asymmetric contact and a provisional 315 Hz damped soundboard mode provide a compact approximation. The score supplies continuous pulls and oscillations within the ±200-cent input limit. No discrete fret contact, sliding noise, independently performed tala strings, validated sympathetic response or player-specific fingering. Weak drone coupling alone cannot establish any of these.

At 8 s the study centroid changed from 793 to 973 Hz. The [pickup performance](https://freesound.org/people/iskweldog/sounds/216060/) yielded 1630 Hz in a 500 ms window from 219.21 s selected by energy rise. Pitch, dynamics, room and transducer differ. These compressed previews are exploratory comparisons only. A coupled physical contact model needs measured force and geometry. A digital waveguide can represent travelling waves and changing length efficiently but requires stable fractional delays under pulls. Modal synthesis keeps partials inspectable. Multisampling captures real attacks at a storage and transition cost. Compare a hybrid of licensed attacks, measured bridge response and a continuously driven string against the current modal baseline on identical phrases.

Future Three.js consumers can use the existing [applied event contract](../architecture/DIGITAL_TWIN_INSTRUMENT_ARCHITECTURE.md) for keys, pedal, strike hand, bend and knob state. Inferred contact geometry must remain labelled. No scene work or synchronized visual claim here.
