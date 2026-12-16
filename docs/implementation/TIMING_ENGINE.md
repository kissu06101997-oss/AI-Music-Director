# Rational timing

Pass integers and fractions.Fraction values. Store nonnegative quarter beats and positive BPM as numerator/denominator strings. musical integrates ordered step changes beginning at beat zero, multiplies by sample rate and rounds once to nearest even. For four beats at 120 BPM followed by one at 60 BPM, the endpoint is 144000 samples at 48 kHz. ticks maps quarter beats to PPQ, default 960.

sample(frame, fps, rate) uses frame × rate / fps from zero origin. At 30000/1001 fps and 48000 Hz, frame 100 maps to 160160. bounds returns absolute start and exclusive end samples. timecode and frames use non-drop HH:MM:SS:FF at rounded nominal fps with unbounded hours and no day rollover. Reject semicolon labels. A timeline may record a drop flag for future import. Do not feed drop-frame data into these helpers. No VFR decoding, tempo ramps, negative preroll or SMPTE drop-frame conversion in this phase.

Tests sample frame positions in steps of 137 up to three million frames at 24000/1001, 30000/1001 and 25 fps. Absolute error must remain within half a sample. Avoid floating decimal substitutes for fractional rates.
