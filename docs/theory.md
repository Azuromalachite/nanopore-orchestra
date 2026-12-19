# ORCH-THEORY · Conditional limits on waveform reproduction

The 4 kHz sample rate in the [P0 data](physics.md) describes the recording clock. How fast the underlying current can change independently is a different question. We can test the distinction with synthetic signals without assuming a specific molecular mechanism.

## THEORY01 · Best approximation in a fixed signal space

For a nonzero target x and orthogonal projection P onto a linear space of allowed signals, define retained energy as

```math
R = \frac{\|Px\|^2}{\|x\|^2}, \qquad
\min_{y\in\mathrm{range}(P)}\frac{\|x-y\|^2}{\|x\|^2}=1-R.
```

The residual is orthogonal to every allowed signal. Expanding the squared error gives the minimum at Px. By Cauchy–Schwarz the largest waveform cosine is √R when Px is nonzero, and zero otherwise. These statements apply to the specified space on the same time grid. They give no bound on listener recognition.

## THEORY02 · Ideal bandwidth

On the 16 kHz evaluation grid, retain only discrete Fourier bins strictly below 2 kHz, excluding the boundary to avoid Nyquist phase ambiguity. This is a periodic, idealized projection. Equal-amplitude 440 and 2600 Hz tones over one second are orthogonal and have equal energy. Exactly half survives. Aliasing, analog filtering and playback electronics are outside this model.

## THEORY03 · Fixed intervals of constant current

Replace each aligned block with its mean, the least-squares constant. Use 40 or 20 samples per block at 16 kHz, corresponding to 400 or 800 independent levels per second. These are hypothetical clocks. Amplitudes are unrestricted. The model assumes fixed boundaries and direct playback without smoothing.

| Target | Below 2 kHz | 400 levels/s | 800 levels/s |
| --- | ---: | ---: | ---: |
| 100 Hz | 100% | 81.07% | 94.98% |
| 440 Hz | 100% | 0.80% | 32.76% |
| 1000 Hz | 100% | 3.16% | 3.28% |
| Four-note motif | 99.998% | 3.73% | 30.97% |

At 440 Hz, each 400-level/s block spans 1.1 cycles, so much of the signed waveform cancels inside the block. The two projections answer separate questions. Their fractions cannot be multiplied. A smoother, variable boundaries or different playback clock changes the space. The values are **not measured nanopore limits**.

## THEORY04 · Timing error

For a sinusoid of frequency f, a timing displacement ε gives phase shift 2πfε. For zero-mean Gaussian displacement of standard deviation σ, the Gaussian characteristic function gives the mean in-phase component

```math
E[\cos(2\pi f\varepsilon)] = \exp(-2\pi^2 f^2\sigma^2).
```

At an illustrative σ of 250 microseconds, the expected component is 0.988 at 100 Hz, 0.788 at 440 Hz and 0.291 at 1 kHz. [The benchmark](../benchmark.py) checks each frequency with 100,000 independent draws and reports Monte Carlo standard errors in [p1.json](../examples/p1.json). The test allows five standard errors. This is an ensemble phase calculation. It does not simulate a monotonic motor trajectory or infer a dwell distribution from two unrelated recordings.

For a later reproduction claim, measure repeatability on the original clock first. Report any clock-adjusted result separately. Choose waveform fidelity or musical recognition as the primary question before examining scores.

See the [finite-window derivation](phase.md) for the effect of fixed starting phase in these benchmarks.
