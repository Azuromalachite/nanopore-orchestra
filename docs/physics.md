# What can we hear in these two reads?

## ORCH-PHYS01 · Sampling bandwidth

Both records report 4,000 samples per second. The Nyquist frequency is 2,000 Hz. This is a sampling bound. Instrument filtering can reduce usable bandwidth further. The 16 kHz WAV export interpolates the recording for compatible playback. At double speed, a recorded 500 Hz oscillation plays at 1,000 Hz and the duration halves.

## ORCH-PHYS02 · Timing uncertainty

The digitizer clock and molecular motion have different roles. The clock sets sample times. [Dwell times vary with molecular context](https://pmc.ncbi.nlm.nih.gov/articles/PMC10311326/), changing how many samples describe a given portion of a molecule.

For a sinusoid, a timing displacement of t seconds changes phase by 360 f t degrees. A one-sample shift here is 0.25 ms, equivalent to 39.6° at 440 Hz and 90° at 1 kHz. A constant delay shifts phase uniformly for each frequency. Varying delays can distort pitch. These numbers illustrate sensitivity and do not estimate motor jitter.

## ORCH-PHYS03 · Variation and noise

Computed on complete records before audio processing using [the renderer](../orchestra.py). AC RMS is the standard deviation of calibrated current. Step RMS measures differences between consecutive samples. The last column divides summed squared FFT magnitudes above 500 Hz by the sum over all positive frequency bins after mean removal and Hann windowing. The 500 Hz split is descriptive.

| Read | Seconds | AC RMS (pA) | Step RMS (pA) | Power fraction above 500 Hz |
| --- | ---: | ---: | ---: | ---: |
| 1 | 1.477 | 12.2191 | 4.4397 | 5.38% |
| 2 | 2.262 | 26.3496 | 4.1430 | 3.16% |

Read 2 has over twice the overall variation and slightly smaller successive changes. Slow changes can dominate the apparent contrast. Both statistics mix biological variation, transitions, drift and sensor noise. Neither isolates noise or supplies an SNR.

## ORCH-PHYS04 · Limits of inference

These are two software test records with no matched reference sound, replicate labels or segmentation of adapters and other recording states. Their spectra cannot establish a universal frequency cutoff for molecular control. A [nanopore channel model](https://www.ce.cit.tum.de/lnt/events/events-2024/2024-coding-theory-and-algorithms-for-dna-based-data-storage/program/) associates overlapping molecular contexts with current levels, so consecutive samples cannot be assumed independently programmable. Playback of a recorded trace alone does not establish inverse design.
