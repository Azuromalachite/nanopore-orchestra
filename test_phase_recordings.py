import hashlib
import itertools
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import numpy as np
from scipy.integrate import quad

from benchmark import ROOT, block_limit
from phase import retention, sweep
from recordings import audit, describe, verified


class PhaseTests(unittest.TestCase):
    def test_published_sweep(self):
        expected = json.loads((ROOT / "phase.json").read_text())
        result = sweep()
        self.assertEqual(len(result["rows"]), 8)
        for row, ref in zip(result["rows"], expected["rows"], strict=True):
            self.assertLess(row["max_absolute_error"], 1e-11)
            for key in ref:
                if key != "max_absolute_error":
                    self.assertAlmostEqual(row[key], ref[key], places=9)

    def test_continuous_quadrature(self):
        for f in (200, 440, 999.75, 1000):
            def tone(t):
                return np.sin(2 * np.pi * f * t + 0.83)
            edges = np.arange(8) / 400
            projected = original = 0
            for a, b in zip(edges, edges[1:]):
                projected += quad(tone, a, b)[0] ** 2 / (b - a)
                original += quad(lambda t: tone(t)**2, a, b)[0]
            ratio = retention(f, 16000, 40, 7, 0.83)["continuous_fixed"]
            self.assertAlmostEqual(ratio, projected / original, places=11)

    def test_noninteger_window(self):
        for f in (17.38, 199.91, 983.14):
            actual = block_limit(np.sin(2*np.pi*f*np.arange(119)/4000 + 0.41), 7)
            self.assertAlmostEqual(retention(f, 4000, 7, 17, 0.41)["discrete_fixed"], actual)

    def test_phase_and_convergence(self):
        result = retention(1000, 16000, 40, 400)
        self.assertAlmostEqual(result["discrete_fixed"], 0.031592678)
        self.assertAlmostEqual(result["discrete_mean"], 0.016421339)
        self.assertAlmostEqual(retention(200, 16000, 40, 400, np.pi/2)["continuous_fixed"], 0)
        fine = retention(1000, 16000000, 40000, 400)
        self.assertAlmostEqual(fine["discrete_fixed"], fine["continuous_fixed"], places=7)

    def test_bad_inputs(self):
        for args in [(0, 4000, 10, 1), (2000, 4000, 10, 1), (440, 4000, 0, 2)]:
            with self.assertRaises(ValueError):
                retention(*args)


class RecordingTests(unittest.TestCase):
    def test_exchangeable_null(self):
        x = [-3, -1, 1, 3]
        ratios = [block_limit(p, 2) for p in itertools.permutations(x)]
        self.assertAlmostEqual(np.mean(ratios), (2 - 1) / (4 - 1))

    def test_nested_identity(self):
        report = json.loads((ROOT / "recordings.json").read_text())
        self.assertEqual(len(report["reads"]), 10)
        for row in report["reads"]:
            slow = row["slow_share"]
            self.assertAlmostEqual(row["middle_r400"], slow + (1-slow)*row["local_r400"],
                                   delta=2e-6)
            self.assertLessEqual(row["middle_r400"], row["middle_r800"])

    def test_offset_invariance(self):
        x = np.random.default_rng(7).normal(size=5000)
        a = describe("test", 4000, x)
        b = describe("test", 4000, x+13)
        for key in ("middle_r400", "local_r400", "origin_span", "middle_above_500hz"):
            self.assertEqual(a[key], b[key])
        with self.assertRaises(ValueError):
            describe("test", 4000, x[:4000])

    def test_hash_verification(self):
        with TemporaryDirectory() as folder:
            path = Path(folder) / "test"
            path.write_bytes(b"abc")
            item = dict(path="test", sha256=hashlib.sha256(b"abc").hexdigest())
            self.assertEqual(verified(path.parent, "unused", item, False), "abc")
            path.write_bytes(b"bad")
            with self.assertRaisesRegex(ValueError, "checksum"):
                verified(path.parent, "unused", item, False)

    def test_duplicate_trace(self):
        x = np.random.default_rng(13).normal(size=5000)
        with patch("recordings.verified", return_value=""), patch(
                "recordings.reads", return_value=[("one", 4000, x), ("two", 4000, x)]):
            with self.assertRaisesRegex(ValueError, "duplicate"):
                audit(Path("."))

    @unittest.skipUnless(os.environ.get("ORCH_CACHE"), "set ORCH_CACHE for source replay")
    def test_source_replay(self):
        self.assertEqual(audit(Path(os.environ["ORCH_CACHE"])),
                         json.loads((ROOT / "recordings.json").read_text()))
