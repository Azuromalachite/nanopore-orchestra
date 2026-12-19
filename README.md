# Nanopore Orchestra

Can the electrical current measured as DNA passes through a nanopore reproduce a chosen sound?

## Play the instrument

Download [Nanopore-Orchestra.html](Nanopore-Orchestra.html) using GitHub’s **Download raw file** button and open it in a desktop browser. The guide includes the recordings and runs offline. Start at low volume.

- **Piano** · Play the white keys with `A S D F G H J K` and the black keys with `W E T Y U`. Use `Z` and `X` to shift octaves. Press `Esc` to stop. Try `A D G H · G D S A`.
- **Time Laboratory** · Compare tape speed and the phase vocoder at 4× duration, then try granular playback or the wavetable. Click a plot to seek and use **Save WAV** to export.
- **[One-Second-in-a-Pore.wav](examples/One-Second-in-a-Pore.wav)** · Hear the complete three-minute composition without running the guide. One second of read `01ec3306` shapes the texture and dynamics. Software supplies the score. The 400-base illustration assumes 400 bases/s. The excerpt’s base count is unknown.

## Original current recordings

Start by listening to two public genomic DNA recordings. Each clip follows the measured current directly. There is no basecalling, note assignment or synthesizer. Start at low volume.

| Recording | Original timing | Double speed |
| --- | --- | --- |
| 1 | [1.477 s](examples/read1-1x.wav) | [0.739 s](examples/read1-2x.wav) |
| 2 | [2.262 s](examples/read2-1x.wav) | [1.131 s](examples/read2-2x.wav) |

The clips demonstrate offline audification. Reproducing a chosen waveform and performing live remain open questions.

## Reproduce the clips

Use Python 3.10+ in an isolated environment. Tested with Python 3.12, NumPy 2.3.5 and SciPy 1.17.0.

```sh
python -m pip install -r requirements.txt
python -m unittest -v
curl -fL https://raw.githubusercontent.com/hasindu2008/slow5tools/8341d93b175cace57f8a6bae6049af6b87630e0c/test/data/raw/s2f/a.slow5 -o sample.slow5
python orchestra.py sample.slow5 output --limit 2
diff examples/report.json output/report.json
```

The report records the SHA-256 of the entire input. Use a fresh output folder for each run. Existing files with matching names will be replaced. The reader supports uncompressed ASCII SLOW5 with integer sample rates up to 16 kHz. It processes one read at a time and hashes the file before rendering.

## P0 research record

- [ORCH-LIT01–05](docs/prior-art.md) covers sound, intentional current shapes, related patents and the scope of the research question.
- [ORCH-PHYS01–04](docs/physics.md) examines bandwidth, timing uncertainty, noise and limits on interpretation.
- [ORCH-AUDIO01–04](docs/audio.md) describes the source, calibration, rendering and checks. [Measured results](examples/report.json) include both reads.

[MIT license](LICENSE) · [Upstream example attribution](examples/NOTICE)

## P1 · How much of a sound survives?

Reversing either recording preserves its whole-clip magnitude spectrum perfectly. A 1% clock stretch of the synthetic four-note control preserves coarse band activity (0.983) but gives almost zero sample-by-sample similarity (−0.005). Keep both measurements when evaluating playback.

```sh
python fidelity.py examples/read1-1x.wav examples/read1-2x.wav
python benchmark.py > output-p1.json
python -m unittest -v
```

Use two mono WAVs with matching sample rates. See [ORCH-MET01–05](docs/metrics.md) for the controls and [ORCH-THEORY01–04](docs/theory.md) for conditional bounds. The [reference results](examples/p1.json) separate measured recording comparisons from synthetic tests. No listening study or molecular waveform reproduction is claimed.

## Fixed-phase theory and ten public recordings

At 1 kHz the zero-phase calculation predicts **3.159%** retained energy, matching P1. Averaging energies over starting phase gives **1.642%**. See the [literature](docs/classical-baseline.md), [derivation](docs/phase.md) and [recording audit](docs/recordings.md).

```sh
python phase.py
python recordings.py .orch-cache --download
ORCH_CACHE=.orch-cache python -m unittest -v
```

The download is opt-in. Omit the flag to use verified files already in the cache. Without ORCH_CACHE the test suite skips only the raw-source replay.

## Does the sound identify a read?

[Listen to ten pairs at the same imposed pitch](examples/paired-notes.wav) · [See the acoustic audit and reproduction steps](docs/acoustics.md)

The ten public recordings showed no stable spectral line above the fitted noise controls. The test recovered a strong added 440 Hz tone in all ten reads and missed weaker tones. Pooling short fragments made even unrelated reads spectrally similar. These are comparisons between halves of existing recordings, without known matched replicates.
