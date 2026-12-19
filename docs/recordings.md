# ORCH-EMP01–05 · How much raw-current variation survives averaging?

**EMP01 · Dataset.** Ten distinct genomic DNA test records from five [slow5tools fixtures](https://github.com/hasindu2008/slow5tools/tree/8341d93b175cace57f8a6bae6049af6b87630e0c/test/data), including both P0 records, contain 161,655 samples (40.414 seconds). The [manifest](../examples/sources.json) pins paths, revision and SHA-256. All report 4 kHz and SQK-LSK109. This convenience sample spans three flow cell product codes. The files test software behavior and may overlap in provenance. Neither reads nor product codes constitute independent biological cohorts.

**EMP02 · Validation.** [The audit](../recordings.py) checks file hashes, P0 calibration and declared lengths, then rejects duplicate IDs or identical calibrated traces. These checks do not detect partially overlapping reads. Only current and acquisition metadata enter the calculations, including for the fixture named basecalled. All ten reads meet the length requirement. No trimming by biological state was performed.

**EMP03 · Spectral baseline.** Apply the [P0 spectral estimator](physics.md) to each whole read and separately to its central second. Each read has equal weight. For odd excess lengths the center starts half a sample early. The 500 Hz split is descriptive. Percentages below are percentages of energy except for the span, which is a difference in percentage points.

| Quantity across ten reads | Minimum | Median | Maximum |
| --- | ---: | ---: | ---: |
| Full recording above 500 Hz | 3.16% | 5.39% | 7.49% |
| Center second above 500 Hz | 4.26% | 5.49% | 7.82% |
| Center retained at 400 blocks/s | 67.19% | 74.98% | 84.02% |
| Center retained at 800 blocks/s | 84.69% | 87.36% | 92.10% |
| 400 blocks/s after local centering | 64.27% | 73.26% | 80.05% |
| 400 blocks/s start-offset span | 0.47 pp | 1.87 pp | 3.93 pp |

**EMP04 · Projection control.** Subtract the mean of each center second and take the squared norm of its block projection divided by the original centered energy. The 10- and 5-sample grids are nested, so higher retention on the finer grid is mathematically required. For a random permutation of n centered values, the expected ratio with B equal blocks is (B−1)/(n−1), or 9.98% for 400 blocks and 4,000 samples. To see this, each randomly selected pair of distinct samples has expected product equal to minus the population variance divided by n−1. Expanding the squared block sums gives the ratio. This baseline destroys temporal dependence. Filtering alone could produce dependence.

**EMP05 · Sensitivity.** Shift each center window forward by 0–9 samples and take the maximum minus minimum retention. This changes both alignment and a few edge samples. Separately, subtract aligned 50 ms means before projecting onto the 400-block grid. For slow energy fraction S and residual retention L, the nested projections obey R = S + (1−S)L. The second P0 read falls from 84.02% to 73.89% after local centering. Slow changes contribute unevenly across reads.

[Per-read results](../examples/recordings.json) describe how well averaging approximates already recorded traces. They do not quantify independent molecular control, audio quality, the achievable energy of a target song or an instrument noise floor. No raw samples are redistributed in this audit.
