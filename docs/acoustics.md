# Can we recognize a read by its sound?

Ten public software-test reads provide a small feasibility check. A stable line was undetected in the original current. The spectral features tested here also failed to identify which two halves belonged together beyond what we would expect within a sequencing run. A fixed oscillator can still turn any of the fragments into an instrument.

[Listen to ten pairs](../examples/paired-notes.wav) · [Per-read measurements](../examples/acoustics.json) · [Source manifest](../examples/sources.json)

## ORCH-TIMBRE01–05 · What shapes the tone?

1. **Source.** Use the same central second of each 4 kHz calibrated recording as the [previous audit](recordings.md). Verify input hashes, IDs and duplicate traces. No base calls or audio resampling enter the spectral measurements.
2. **Spectrum.** Average four squared Fourier magnitudes from disjoint 250 ms frames after subtracting each frame mean and applying a Hann window. Normalize over bins from 20 Hz inclusive to 2 kHz exclusive. The boundaries of the seven bands in Hz are 20, 50, 100, 200, 400, 800, 1600 and 2000. Use two frames per half for comparisons.
3. **Descriptors.** Median power-weighted frequency was 167 Hz (range 134–189). Median frequency containing 85% of cumulative power was 244 Hz (188–276). Median spectral flatness, geometric divided by arithmetic mean power, was 0.139 (0.094–0.160). These summarize spectral shape. They cannot establish listener perception or identify a fundamental.
4. **Single fragment.** Take the first 16 samples (4 ms) from each half without searching for attractive examples. Discard the DC and Nyquist terms and normalize the seven complex Fourier coefficients to unit norm. The power fingerprint ignores phase. The audio preserves relative phases.
5. **Listening control.** Synthesize one second per fragment with harmonics 1–7 of 440 Hz at a 16 kHz sample rate, fixed gain and 25 ms edge fades. Each pair starts 2.5 seconds apart in the figure's row order. The second sound begins 1.25 seconds after the first. An imposed period fixes the harmonic grid, though the strongest harmonic can differ. This probe uses shorter fragments than the interactive piano and omits its loudness modulation.

## ORCH-PITCH01–04 · Is there a stable frequency?

![Measured line persistence and detection of added tones](acoustics.svg)

1. **Search.** At each center frequency from 80 through 800 Hz in 4 Hz increments, divide power in the center and two neighboring bins by total power over 76–804 Hz inclusive. Take the minimum fraction across four frames, then maximize over centers. A single loud transient cannot win unless the other frames support the same frequency.
2. **Noise comparison.** For each read, generate 999 sets of four independent Gaussian frames shaped by that frame's estimated spectral power smoothed with a Gaussian (32 Hz standard deviation). Apply the same centering, window and full search. The upper-tail Monte Carlo estimate is (1 + exceedances including ties) / 1000. Adjust across ten reads with Holm's method at 0.05. This fitted noise model is an approximation. The orange markers are unadjusted percentiles.
3. **Sensitivity.** Add a 440 Hz sine to each original trace at 0.25, 0.50 and 1.00 times its RMS after retaining Fourier bins from 80 to 800 Hz. Refit the noise model and apply Holm separately at each level. Count a recovery only if 440 Hz wins and passes. The winning frequency was 440 Hz in 1, 10 and 10 reads. Corrected detections were **0, 4 and 10**. This is a grid-aligned pure tone control. It does not measure sensitivity to drifting or harmonic pitches.
4. **Interpretation.** Original winning frequencies ranged from 84 to 140 Hz. None passed even the unadjusted cutoff (minimum p = 0.214). Weak periodicity remains possible. The simulations use seed 20261220 plus zero-based read index with offsets 100, 200 and 300 for the added tones.

## ORCH-REPRO01–05 · Is the sound specific to a read?

1. **Split.** Compare disjoint first and second halves of the same central second. Each half covers different material. There are no labeled repeated measurements of the same sequence.
2. **Features.** Compare seven-band power, single-fragment harmonic power and a sensitivity analysis that pools unnormalized harmonic powers from all 125 nonoverlapping 4 ms fragments per half before normalization.
3. **Identification.** Compute Hellinger distance (Euclidean distance of square-root probabilities divided by √2). Zero is identical. For each first half, find the closest of all ten second halves. Split credit across exact or numerical ties. Chance expectation under uniform assignment is one correct match in ten.
4. **Run control.** Group by the SLOW5 run ID, giving groups of 4, 2, 2 and 2 reads. Enumerate all 192 within-run permutations of second halves. The one-sided p-value is the proportion with mean paired distance at most the observed value, including identity. The comparison column averages each read's distance to its other same-run candidates, weighting reads equally. This exploratory reference assumes exchangeability within runs. The three tests are unadjusted.
5. **Result.** Pooling reduces typical distances in both groups. All three representations failed to show a same-read advantage at 0.05. Failure to detect a difference does not establish equivalence.

| Power representation | Mean paired distance | Other reads in same run | Correct / 10 | Within-run p |
| --- | ---: | ---: | ---: | ---: |
| Frequency bands | 0.1008 | 0.0944 | 0 | 0.5104 |
| One fragment | 0.3976 | 0.4142 | 1 | 0.2969 |
| 125 pooled fragments | 0.0413 | 0.0396 | 1 | 0.5052 |

The next discriminating dataset would contain repeated observations of the same known material across independent runs, with run labels kept out of the features. The current fixtures cannot distinguish molecular effects from recording conditions or establish species-specific timbre.

## Reproduce

From the repository root with the existing requirements installed, use the pinned cache from the recording audit. The first command retrieves missing files and verifies hashes. Omit it for an existing cache.

```sh
python recordings.py .orch-cache --download > /dev/null
python acoustics.py .orch-cache output
python acoustic_plot.py output/acoustics.json > output/acoustics.svg
ORCH_CACHE=.orch-cache python -m unittest
```

The JSON and WAV are regenerated by the source replay test. The offline tests check the figure, signal controls, tie handling and published audio structure. The [upstream notice](../examples/NOTICE) covers the example inputs.
