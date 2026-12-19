# ORCH-MET · What does a high score mean?

For waveform reproduction, report the signed waveform score on the original clock and the duration ratio first. Use the other scores to identify how the signals differ. The examples below show why an average of all scores would be misleading.

## MET01 · Comparison contract

[The CLI](../fidelity.py) accepts two mono WAVs at the same sample rate (at least 100 Hz). It rejects silent, empty, nonfinite and multichannel signals. Duration ratio is candidate length divided by reference length. Start at sample zero and pad the shorter tail with zeros. No trimming, DC removal or clock correction takes place. The P0 WAVs already have their means removed before export. Compare like preprocessing and check DC offsets in external files.

All similarities are cosines, the dot product divided by the product of vector lengths. Positive gain drops out, so the results cannot assess loudness or calibrated current.

## MET02 · Waveform and constant delay

The signed waveform cosine ranges from −1 to 1. Inverting polarity gives −1 even for otherwise identical audio. A secondary diagnostic searches integer shifts within ±50 ms using full-length norms and zero outside each signal. Positive lag means the candidate is late. A lag peak can be ambiguous for repeating tones. It does not replace the zero-lag score.

## MET03 · Spectrum

Compare the magnitudes of the one-sided full-length Fourier transforms. Reversal preserves magnitude exactly for real signals. Phase and order disappear. A small frequency change can also push a narrow peak into another bin.

## MET04 · Time and frequency

Split into consecutive 50 ms rectangular frames, rounded to whole samples with zero fill at the end. Sum squared Fourier magnitudes in bands split at 125, 250, 500, 1000, 2000 and 4000 Hz up to Nyquist. Count both frequency signs except at DC and Nyquist. Compare square roots of band energies as one time-by-band array. The envelope uses total root energy per frame instead. Frame boundaries influence both scores. These coarse descriptors have no human recognition calibration.

## MET05 · Stress tests

[Reproduction script](../benchmark.py) and [full results](../examples/p1.json). The 16 kHz control has four equal 250 ms sine tones at 320, 640, 1280 and 320 Hz. The delay truncates its last 10 ms. The stretch resamples by 101/100 while holding playback rate fixed. The noise control is independent Gaussian audio with seed 20261219. The read comparisons use the published P0 WAVs, including fades.

| Candidate | Duration ratio | Waveform | Spectrum | Envelope | Timed bands |
| --- | ---: | ---: | ---: | ---: | ---: |
| Identical motif | 1 | 1 | 1 | 1 | 1 |
| Reversed motif | 1 | −0.496 | 1 | 1 | 0.500 |
| 10 ms delay | 1 | 0.028 | 0.996 | 1.000 | 0.983 |
| 1% stretch | 1.01 | −0.005 | 0.273 | 0.995 | 0.983 |
| Noise | 1 | −0.003 | 0.090 | 1.000 | 0.245 |
| Read 1 reversed | 1 | 0.040 | 1 | 0.949 | 0.936 |
| Read 2 reversed | 1 | −0.062 | 1 | 0.411 | 0.403 |
| Read 1 at 2× | 0.5 | −0.010 | 0.750 | 0.659 | 0.622 |
| Read 2 at 2× | 0.5 | 0.021 | 0.885 | 0.327 | 0.301 |

The 10 ms delay recovers to 0.995 at the correct lag. The stretched motif peaks at only 0.109 across that same lag search. A single time shift fixes a start error much better than a clock error. Even noise has a nearly perfect envelope against this constant-amplitude motif. Neither recording is a replicate or a known melody.
