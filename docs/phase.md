# ORCH-THEORY05–07 · Resolving the 1 kHz discrepancy

The earlier [benchmark](theory.md) gives **3.159%** retained energy at 1 kHz. The discrete phase-averaged formula gives **1.642%**. Both use 400 blocks/s. The difference comes from phase locking to the block grid.

## THEORY05 · Continuous reference

Write q = f/Fs in cycles/sample, M for samples per block, B for block count and sinc(z) = sin(πz)/(πz), extended by continuity at zero. In units of samples, the input is sin(2πqt + φ). On each interval of length M the squared-error minimizing constant is its integral divided by M. Integrating gives a sine evaluated at the block midpoint multiplied by gain g = sinc(Mq). Averaging projected and original energies separately over a uniform starting phase gives ratio g².

## THEORY06 · Exact discrete and finite-window versions

For samples indexed 0 through M−1, summing the complex geometric series gives gain sinc(Mq)/sinc(q) and shifts the midpoint earlier by half a sample. Applying the same calculation to the doubled frequency gives h for the input energy.

| Model | Midpoint offset d | Mean gain g | Double-frequency gain h |
| --- | --- | --- | --- |
| Continuous | M/2 | sinc(Mq) | sinc(2Mq) |
| Discrete | (M−1)/2 | sinc(Mq)/sinc(q) | sinc(2Mq)/sinc(2q) |

For blocks k = 0,…,B−1 define

```math
C = B^{-1}\sum_{k=0}^{B-1}\cos\left(2\phi+4\pi q(kM+d)\right).
```

Squaring the block means gives mean projected energy g²(1−C)/2. Integrating or summing the squared input gives mean original energy (1−hC)/2. Hence

```math
R(\phi)=g^2\frac{1-C}{1-hC}.
```

Use complete blocks, nonzero energy and 0 < f < Fs/2. The ratio of phase-mean energies is g² because the phase mean of C vanishes. The mean of individual ratios need not equal that ratio. The fixed-phase denominator matters on short or noninteger-cycle windows.

## THEORY07 · Exceptional frequencies

When 2Mq is an integer, all doubled phases coincide modulo 2π. At an integer number of cycles per block g vanishes. At half-integer cycles the starting phase can dominate. Otherwise cancellation is exact when 2BMq is an integer, and incomplete cancellation can persist near a resonance on finite windows.

| Hz | Continuous phase mean | Discrete phase mean | Discrete zero phase |
| ---: | ---: | ---: | ---: |
| 200 | 40.528% | 40.549% | 80.974% |
| 440 | 0.800% | 0.802% | 0.802% |
| 999.75 | 1.622% | 1.643% | 1.243% |
| 1000 | 1.621% | 1.642% | 3.159% |
| 1001 | 1.618% | 1.639% | 1.639% |
| 2600 | 0.240% | 0.262% | 0.399% |

[Calculation](../phase.py) · [Eight-frequency sweep](../examples/phase.json). The table uses one second at 16 kHz, width 40. The direct check uses 32 phases jπ/32 per frequency, covering one full energy period. The maximum discrepancy from explicit P1 block means was below 3 × 10⁻¹⁴ on the reference run. Independent quadrature tests check continuous integration. These are numerical checks of a derivation, not formal verification.
