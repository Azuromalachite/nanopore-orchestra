import json
import os
from pathlib import Path
import unittest
import xml.etree.ElementTree as ET

import numpy as np
from scipy.io import wavfile

from acoustic_plot import render
from acoustics import analyze, harmonics, holm, match, note, pitch, pooled, timbre

ROOT = Path(__file__).parent
EX = ROOT / "examples"
RESULTS = json.loads((EX / "acoustics.json").read_text())


class AcousticTests(unittest.TestCase):
    def setUp(self):
        self.x = np.sin(2 * np.pi * 440 * np.arange(4000) / 4000)

    def test_sine(self):
        self.assertAlmostEqual(timbre(self.x)["centroid_hz"], 440, places=4)
        result = pitch(self.x, np.random.default_rng(10), 99)
        self.assertEqual(result["candidate_hz"], 440)
        self.assertEqual(result["p"], 0.01)

    def test_gain_and_offset(self):
        for f in (harmonics, pooled, lambda x: timbre(x)["bands"]):
            np.testing.assert_allclose(f(self.x), f(3*self.x + 100), atol=1e-12)

    def test_unpitched_inputs(self):
        for f in (harmonics, pooled, timbre):
            with self.assertRaises(ValueError):
                f(np.zeros(4000))

    def test_holm(self):
        np.testing.assert_allclose(holm([.06, .01, .03, .9]), [.12, .04, .09, .9])

    def test_pairing_and_ties(self):
        rows = np.eye(4)
        r = match(rows, rows, [0, 0, 1, 1])
        self.assertEqual((r["top1_credit"], r["p_within_run"]), (4, .25))
        tied = match(np.ones((4, 1)), np.ones((4, 1)), [0, 0, 1, 1])
        self.assertEqual((tied["top1_credit"], tied["p_within_run"]), (1, 1))

    def test_wav(self):
        rate, samples = wavfile.read(EX / "paired-notes.wav")
        self.assertEqual((rate, len(samples)), (16000, 396000))
        self.assertLess(np.max(np.abs(samples.astype(float))), 32767)
        for i in range(20):
            clip = samples[i*20000:i*20000+16000]
            self.assertGreater(clip.std(), 100)
            self.assertFalse(samples[i*20000+16000:(i+1)*20000].any())
        one = note(np.sin(2*np.pi*np.arange(16)/16))
        self.assertEqual(np.argmax(abs(np.fft.rfft(one))), 440)

    def test_figure(self):
        svg = (ROOT / "docs/acoustics.svg").read_text()
        ET.fromstring(svg)
        self.assertEqual(svg, render(RESULTS))

    @unittest.skipUnless(os.environ.get("ORCH_CACHE"), "set ORCH_CACHE to replay recordings")
    def test_regenerate(self):
        result, audio = analyze(Path(os.environ["ORCH_CACHE"]))
        self.assertEqual(result, RESULTS)
        np.testing.assert_array_equal(audio, wavfile.read(EX / "paired-notes.wav")[1])
