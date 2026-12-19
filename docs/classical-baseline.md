# ORCH-LIT06–10 · What the projection formula assumes

These five entries connect the [P1 models](theory.md) to the [finite-window calculation](phase.md). They also delimit what we can conclude from the [recordings](recordings.md).

| Bundle | Source and location | Consequence for this study |
| --- | --- | --- |
| LIT06 · Haar averages | Joris Roos, [Analysis II](https://faculty.uml.edu/joris_roos/files/19.2.522/lecture_notes.pdf#page=40), ch. 3, Haar approximation | On a dyadic partition the orthogonal projection replaces a signal by interval means. Minimizing squared error independently on every block extends the argument to arbitrary fixed partitions. |
| LIT07 · Splines | Blu & Unser (1999), [Quantitative Fourier Analysis of Approximation Techniques, Part I](https://doi.org/10.1109/78.790659), [Eq. 10, Theorems 2–3 and Table II](https://mil.ee.ntu.edu.tw/pdfs/blu9901.pdf#page=7) | A degree-zero spline has order one. Its minimum-error kernel reduces to one minus squared sinc. Translation-averaged error and stationary-process error require their own averaging assumptions. Below we derive the sinusoid result directly by phase averaging. |
| LIT08 · Discrete averages | Columbia EE, [Moving average frequency response](https://www.ee.columbia.edu/~dpwe/classes/e4810-2004-09/lectures/L05-fdsys-2up.pdf#page=5) | A length-M box average has a sine-ratio gain and a midpoint phase. Keeping one mean per block introduces dependence on the starting phase that the filter magnitude alone misses. |
| LIT09 · Sample holds | Analog Devices, [Equalizing Techniques Flatten DAC Frequency Response](https://www.analog.com/en/resources/technical-articles/equalizing-techniques-flatten-dac-frequency-response.html), Fig. 2 | Holding supplied samples gives a sinc amplitude envelope. Our least-squares problem also chooses the amplitudes. A DAC response alone cannot establish a best-approximation error. |
| LIT10 · Molecular timing | [An information theory approach to quantifying the sequence-dependent response of nucleic acid motors](https://doi.org/10.1038/s41467-026-69867-2), Nature Communications 17, 3231 (2026), Fig. 1 | Hel308 dwell times and backward steps depend on molecular context. The motor in that study is not assumed to describe our fixtures. The 400 and 800 blocks/s grids are analysis choices. |

The sinc result is classical. Our contribution here is an explicit finite-window check of the repository's benchmark, including initial phase and the actual input energy. No claim of a new approximation theorem is intended.
