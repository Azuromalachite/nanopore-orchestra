import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
import wave

import numpy as np

from orchestra import COLUMNS, RATE, measure, reads, render, run

HEADER = "\t".join(COLUMNS) + "\n"
ROW = "test\t0\t4\t-2\t8\t4000\t3\t1,2,4\textra\n"


class TestOrchestra(unittest.TestCase):
    def test_calibration(self):
        name, rate, x = next(reads(iter(["@run_id\tA\n", HEADER, ROW])))
        self.assertEqual((name, rate), ("test", 4000))
        np.testing.assert_array_equal(x, [-2, 0, 4])

    def test_invalid(self):
        for bad in [ROW.replace("4000", value) for value in ("0", "nan", "4000.5")] + [
                ROW.replace("1,2,4", v) for v in ("1,2", "1,2,x", "1,2,32768")]:
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                list(reads(iter([HEADER, bad])))
        with self.assertRaises(ValueError):
            list(reads(iter([ROW])))

    def test_dc(self):
        x = np.full(1000, 81.3)
        self.assertFalse(render(x, 4000, 1).any())
        self.assertIsNone(measure("dc", 4000, x)["fraction_above_500hz"])

    def test_tone(self):
        x = 30 + np.sin(2 * np.pi * 440 * np.arange(4000) / 4000)
        for speed in (1, 2):
            y = render(x, 4000, speed)
            self.assertEqual(len(y), RATE // speed)
            self.assertLess(np.abs(y).max(), 22000)
            peak = np.argmax(abs(np.fft.rfft(y))) * RATE / len(y)
            self.assertEqual(peak, 440 * speed)
        self.assertLess(measure("tone", 4000, x)["fraction_above_500hz"], 1e-6)

    def test_output_and_limit(self):
        with TemporaryDirectory() as folder:
            source = Path(folder) / "test.slow5"
            source.write_text(HEADER + ROW * 2)
            out = Path(folder) / "out"
            run(source, out, 1)
            report = json.loads((out / "report.json").read_text())
            self.assertEqual(len(report["reads"]), 1)
            for clip in report["reads"][0]["audio"]:
                with wave.open(str(out / clip["file"])) as f:
                    self.assertEqual((f.getframerate(), f.getnchannels(), f.getsampwidth()),
                                     (RATE, 1, 2))
                    self.assertEqual(f.getnframes(), clip["frames"])

    def test_public_artifacts(self):
        folder = Path(__file__).parent / "examples"
        for row in json.loads((folder / "report.json").read_text())["reads"]:
            for clip in row["audio"]:
                with wave.open(str(folder / clip["file"])) as f:
                    self.assertAlmostEqual(f.getnframes() / f.getframerate(),
                                           row["seconds"] / clip["speed"])
                    audio = np.frombuffer(f.readframes(f.getnframes()), dtype="<i2")
                    self.assertEqual(len(audio), clip["frames"])
                    self.assertTrue(0 < abs(audio.astype(float)).max() < 32767)
