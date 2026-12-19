# From raw current to sound

## ORCH-AUDIO01 · Source

[slow5tools test fixture at a pinned revision](https://github.com/hasindu2008/slow5tools/blob/8341d93b175cace57f8a6bae6049af6b87630e0c/test/data/raw/s2f/a.slow5) supplies two records. The header reports genomic DNA, FLO-PRO002 and SQK-LSK109. Species and sample provenance are unverified. The [report](../examples/report.json) preserves read IDs, input digest and sample counts. See the [upstream notice](../examples/NOTICE).

## ORCH-AUDIO02 · Calibration

Following the [SLOW5 format](https://hasindu2008.github.io/slow5specs/summary.html), use each row's own calibration. Current in picoamperes equals (ADC + offset) × range / digitisation. Check the declared count against the raw values. Only the first eight fields are needed. No FASTQ, sequence labels or external signal model enter the audio path.

## ORCH-AUDIO03 · Rendering

Remove each read's mean. Use polyphase resampling to 16 kHz at the original playback clock and at twice that clock. Normalize each clip independently to 65% of full scale, apply up to 5 ms linear edge fades and round to mono signed 16-bit PCM. A flat trace yields silence. Compare absolute amplitudes in the report because peak normalization removes that information from the clips. Offline mean subtraction and normalization use the complete read.

## ORCH-AUDIO04 · Verification

Follow the [reproduction commands](../README.md). A one-second synthetic 440 Hz control should occupy 16,000 frames and peak at 440 Hz. Double speed should give 8,000 frames and 880 Hz. Tests also check calibration, malformed input, silence, read selection and the four published clips. The control tests the audio path only. It says nothing about producing 440 Hz from DNA.
