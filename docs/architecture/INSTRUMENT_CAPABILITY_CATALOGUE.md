# Functional instrument catalogue

Design hypotheses for R06/08/35. S = sampled layers or mapped strokes via SF2/SFZ if available. P = physical, modal or procedural prototype in STK/Csound or equivalent. H = hybrid. None of the following controls has been verified end-to-end except basic MIDI playback of one upright. Staff labels are semantic, never substitute General MIDI timbres without a disclosed, approved preview.

| Family | Acoustic proposal and performance state | Visual binding and test required |
|---|---|---|
| Grand and upright pianos | S/H velocity layers, release samples, pedal, half-pedal and sympathetic coupling | 88 key transforms where applicable, hammer and damper state. Check repeated attacks and pedal lift separately |
| Violin through double bass | S legato transitions and bow changes, CC dynamics and vibrato | bow contact, finger position. Validate string crossings and exposed attacks |
| Woodwinds | S/H breath, tongue, register, overblow | key pads and breath envelope. Check phrase lengths and register joins |
| Brass | S/P pressure, lip slur, mute and attack | valves or slide. Check partial transitions and breath reset |
| Harp | S/H individual strings, pedal tuning and damping | pluck and pedal position. Confirm retuning constraints |
| Acoustic/electric guitar and bass | H fret, string, pick direction, bend, palm mute and amp stage | string geometry and fret reach. Reject impossible voicing |
| Orchestra percussion and drum kit | S/P mallet, location, round robin, choke groups, hi-hat openness | hit surface and contact, choke. Verify alternate strikes and cymbal tails |
| Electronic and experimental | P wavetable, FM, filters, modal or granular macros | parameter IDs to knobs, pads and switches. Compare automation and preset recall |
| Choir/vocal banks | S vowel, consonant onset, syllable transitions and breaths | phrase and mouth cue only if supplied. Verify consent and word timing, no voice cloning |
| Regional and sound design | S/H local technique dictionary or cleared grain sources and controlled random seed | custom rig and named reviewer. Validate source attribution and replay |

## Indian traditions

Keep tonic, tuning, drone, swara variants, phrase contour and cycle position in score context. Tala membership informs phrasing and accents, never automatic quantization. Store stroke, hand, contact, bend depth, speed and release in a versioned performance extension. Phase 4 currently carries a subset. Do not write new fields into its strict schema. Derive device controls in a separate plan. Each row needs recordings, labels and two qualified practitioners of the relevant tradition before idiomatic claims. Regional variants need separate packs.

| Instrument | Acoustic and gesture hypothesis | Rig state and specialist test |
|---|---|---|
| Tabla | S/H separate dayan/bayan zones, open/muted and compound bols, bayan pressure glide | independent hands, pressure. Check Dha/Dhin/Na/Tin mappings and sustained bass across cycle |
| Mridangam | S/P distinct heads, loaded membrane modes and damping | palm and finger contacts. Verify stroke syllables and bass modulation with Carnatic player |
| Ghatam | S/P ceramic body modes by strike location, mouth aperture | rim/body zones and opening. Check bass change against gesture |
| Kanjira | S/H pressure-dependent membrane tension and jingle response | holding hand and strikes. Check pressure pitch versus attack |
| Veena | H pluck, fret pull, gamaka trajectory and resonator | string displacement and slide. Compare measured contour and decay |
| Sitar | H meend, bridge buzz, sympathetic strings and chikari | lateral pulls and drone plucks. Verify bend span and sympathetic sustain |
| Sarod | H fretless glide, nail stop and pick alternation | continuous stop position. Check connections without reattack |
| Santoor | S/H paired mallets, repeated attacks, course ring and damping | mallet targets. Verify rolls and ringing decay |
| Sarangi | S/H bowed slides, pressure and sympathetic resonance | bow reversal and stop trajectory. Compare smoothness and noise floor |
| Bansuri | H airflow, partial hole closure and register changes | ventilation and breath. Test continuous pitch and breath gaps |
| Shehnai | S/P reed pressure, fingering and ornament transitions | reed and finger controls. Verify timbre over pitch contours |
| Nadaswaram | S/P independent regional reed and bore model, sustained air and gamaka | phrase and hole state. Validate range and continuous-air transitions independently |
| Tanpura | H staggered open strings, tonic-relative tuning and bridge interaction | cyclic plucks and decays. Check beating and drone continuity |
| Harmonium | S/P airflow, reed stops, keying and couplers | keys, bellows and stops. Reject independent note bends without actual support |
| Dholak and regional percussion | S split heads, stroke pairs, damping and locality-specific vocabulary | hand allocation and accent cycle. Validate local variants separately |

MIDI note, CC and bend messages can carry a projection. A wheel event cannot establish a realistic jawari interaction, sympathetic response or a correct gamaka. The present ±2 semitone range will fail some pulls. Require verified alternate tuning or native continuous pitch support and a reviewed compiler extension. Otherwise return an unsupported-gesture diagnostic. See [research basis](../research/PHASE_5_READINESS_RESEARCH.md).
