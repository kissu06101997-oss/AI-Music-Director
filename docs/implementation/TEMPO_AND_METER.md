# Rational musical clocks

Positions are absolute quarter notes, encoded as unsigned numerator/positive denominator strings. Onsets may be zero. Duration, tuning and BPM must be positive. Numeric floats in the canonical document are rejected. Write reduced fractions using ratio. Fraction operations govern all timing. Use the existing [timing helpers](TIMING_ENGINE.md) for frame and non-drop timecode.

The first tempo and meter entries occur at zero. Step tempos must increase in position and lie before the score end. Integrate each quarter span times 60/BPM, sum exactly, then round once to the nearest even sample. from_samples consumes the same spans in seconds before converting the residual back to beats. from_ticks returns tick/PPQ. MIDI projects absolute endpoints at 960 PPQ. Never accumulate rounded deltas.

A bar spans 4 × numerator/denominator quarter notes. Denominators are powers of two through 64. Numerators range from 1 to 255. A positive pickup shortens M1 only and must be smaller than the initial full bar. A meter change must start a generated measure. address returns the measure ID and zero-based quarter offset. In a one-quarter pickup followed by 4/4 then 6/8, M2 starts at 1, M3 at 5 and beat 7 is M3 + 2. A work can contain up to 20000 measures.

R03 case 20 ends near quarter 16384. Rounding at sevenths exercises a non-grid endpoint. Additional tests use 9000001/3 quarters. Tempo ramps, independent polymeter, negative preroll, swing grids and SMPTE division in MIDI are outside this projection.
