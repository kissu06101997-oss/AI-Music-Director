# Mix, listening and technical release

Save gain, pan law, inserts, parameter units, bypass, pre/post sends, group membership, sidechain sources, automation breakpoints and interpolation by stable ID. Apply gain staging before EQ, dynamics, optional saturation, reverb and delay. Maintain dialogue priority regions and approve ducking visually and by ear. Check mono and multichannel fold-downs. Record every adjustment as an editable diff.

Print aligned music, dialogue, Foley, effects, ambience and shared returns at a documented tap. Count each return once. Null-test against the same linear summing point with identical trim and delay. Nonlinear master processing requires a separate full mix print. Do not require independent limited stems to sum to that master.

## Listening and QC

Analysis workers receive time-bounded PCM. Return interval, channel, measurement, units, confidence and evidence clip reference. Listen for edit clicks, pumping, masking, unnatural phrasing and dialogue loss in randomized level-matched comparisons on headphones and reference speakers. Models may propose issues with timestamps. Human reviewers resolve disagreements before delivery.

| Check | Initial disposition |
|---|---|
| Container, rate, depth, sample count, layout, time reference, metadata, ADM | fail on profile mismatch or invalid links |
| Missing stem, wrong offset, non-finite samples, unexplained dropped blocks, clipped integer output | fail and identify first sample |
| Integrated, short-term and momentary loudness, sample and true peak | enforce named delivery limits and report all measured values |
| Absolute DC mean >0.001 full scale, correlation below −0.5 for 1 s, unexpected silence >250 ms | require listening decision with time span |
| Stem residual, timing and provenance | fail outside R05/R15 or missing rights |

Premaster, trim, limit if required, convert, then remeasure the actual deliverable. Use BS.1770-5 reference tests and an R128 broadcast fixture. Obtain cinema, streaming, game and music specifications independently. A missing profile blocks labelled delivery. No universal loudness preset.

[Acceptance tests](../planning/ACCEPTANCE_CRITERIA.md) · R12, R15, R19 · [Decisions](../decisions/README.md)
