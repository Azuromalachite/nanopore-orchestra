import json
import tempfile
import unittest
from pathlib import Path

import numpy as np
from scipy.io import wavfile

from benchmark import ROOT, band_limit, block_limit, experiment, jitter
from fidelity import bands, compare, compare_files


class FidelityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.results = experiment()
        cls.rows = cls.results["comparisons"]

    def test_identity_and_polarity(self):
        for key in ("waveform", "spectrum", "envelope", "timed_bands"):
            self.assertAlmostEqual(self.rows["identity"][key], 1)
            self.assertAlmostEqual(self.rows["inverted"][key], -1 if key == "waveform" else 1)

    def test_reversal(self):
        for key in ("reversed", "read1_reversed", "read2_reversed"):
            self.assertAlmostEqual(self.rows[key]["spectrum"], 1)
            self.assertLess(self.rows[key]["waveform"], 0.1)
        self.assertAlmostEqual(self.rows["reversed"]["timed_bands"], 0.5)

    def test_lag(self):
        row = self.rows["delayed_10ms"]
        self.assertEqual(row["best_lag_ms"], 10)
        self.assertGreater(row["best_lag_waveform"], 0.99)
        self.assertLess(row["waveform"], 0.05)

    def test_rate_error(self):
        row = self.rows["stretch_1pct"]
        self.assertEqual(row["duration_ratio"], 1.01)
        self.assertGreater(row["timed_bands"], 0.98)
        self.assertLess(abs(row["waveform"]), 0.01)

    def test_unmatched_tail(self):
        row = compare([1, -1], [1, -1, 1, -1], 4000)
        self.assertAlmostEqual(row["waveform"], 1 / np.sqrt(2))
        self.assertEqual(row["duration_ratio"], 2)

    def test_bands_preserve_energy(self):
        for width in (200, 201):
            x = np.arange(width) - 21
            self.assertAlmostEqual(np.sum(bands(x, width * 20)**2) / width,
                                   np.sum(x**2))

    def test_bad_inputs(self):
        for x in ([0, 0], [1, np.nan], [np.inf, 1], [[1, 2]], []):
            with self.assertRaises(ValueError):
                compare(x, [1, -1], 4000)
        with tempfile.TemporaryDirectory() as folder:
            a, b = Path(folder) / "a.wav", Path(folder) / "b.wav"
            for path, rate in [(a, 4000), (b, 8000)]:
                wavfile.write(path, rate, np.array([127, 129], dtype=np.uint8))
            with self.assertRaises(ValueError):
                compare_files(a, b)

    def test_wav_pair(self):
        row = compare_files(ROOT / "read1-1x.wav", ROOT / "read1-2x.wav")
        self.assertEqual(row["duration_ratio"], 0.5)
        self.assertAlmostEqual(row["waveform"], self.rows["read1_double_speed"]["waveform"])

    def test_band_projection(self):
        self.assertAlmostEqual(self.results["retained_energy"]["mixed_440_2600"]["below_2000hz"], 0.5)
        self.assertAlmostEqual(band_limit([1, -1] * 8, 4000, 2000), 0)
        with self.assertRaises(ValueError):
            band_limit([1, 2], 4000, 3000)

    def test_blocks(self):
        self.assertAlmostEqual(block_limit([1, -1, 1, -1], 2), 0)
        self.assertAlmostEqual(block_limit([1, 1, -1, -1], 2), 1)
        for vals in self.results["retained_energy"].values():
            self.assertLessEqual(vals["blocks_400hz"], vals["blocks_800hz"] + 1e-12)
        with self.assertRaises(ValueError):
            block_limit([1, 1, 2], 2)

    def test_jitter(self):
        self.assertEqual(jitter(440, 0, np.random.default_rng(0))["simulated"], 1)
        for row in self.results["jitter_250us"].values():
            self.assertLess(abs(row["simulated"] - row["expected"]), 5 * row["standard_error"])

    def test_published_results(self):
        expected = json.loads((ROOT / "p1.json").read_text())
        # Stored values have six decimals. BLAS reduction order can shift ties.
        self.assertEqual(self.results.keys(), expected.keys())
        for section, rows in expected.items():
            self.assertEqual(self.results[section].keys(), rows.keys())
            for key, row in rows.items():
                actual = self.results[section][key]
                self.assertEqual(actual.keys(), row.keys())
                for metric, value in row.items():
                    with self.subTest(section=section, key=key, metric=metric):
                        self.assertAlmostEqual(actual[metric], value, delta=5.01e-7)
