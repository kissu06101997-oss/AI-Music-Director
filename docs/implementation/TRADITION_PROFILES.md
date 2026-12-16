# Tradition profiles

The tradition/1.0 contract in music.json carries ID, tradition and subtradition, review owner, technique, bol and swara vocabularies and sounding range bounds. Each semantic instrument refers to a profile independently of patch selection. validate_profile checks the definition and validate checks references and vocabulary. To add a reviewed tradition, register a distinct profile, attribute its reviewer and add accepted and rejected phrases. Built-ins are unreviewed engineering examples. Default range 0–127 is a hook, not a physical instrument range.

| ID | Demonstrated intent |
|---|---|
| western | Orchestral spelling, clefs, chromatic transposition, phrase and voice, basic articulation names |
| hindustani | Melodic Sa Re Ga Ma Pa Dha Ni labels relative to a declared tonic and meend samples |
| carnatic | Separate Sa Ri Ga Ma Pa Dha Ni vocabulary and gamaka samples |
| tabla | Stroke technique with Dha, Dhin, Na and Tin vocabulary linked to tala metadata |

The score stores tonic and drone as MIDI pitches, tuning reference as a rational frequency and cycle name and length independently. A note may retain a role and a written/sounding realization. Spelling is not inferred from swara. There is no automatic raga grammar, intonation system, bol fingering, tala accent model or drone synthesis. Meend and gamaka require explicit bend data. Indian semantic labels survive canonical serialization and project restore. Plain MIDI keeps supported control points and MusicXML keeps supported notation. Neither interchange file alone preserves these tradition profiles. R06 remains a later musician-reviewed gate.
