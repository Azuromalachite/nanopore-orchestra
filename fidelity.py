"""Compare two mono signals on the same clock. No alignment or pitch correction."""
import argparse
import json
from pathlib import Path

import numpy as np
from scipy.io import wavfile
from scipy.signal import correlate


def signal(x):
    x = np.asarray(x, dtype=float)
    if x.ndim != 1 or x.size < 2 or not np.isfinite(x).all():
        raise ValueError("expected at least two finite mono samples")
    peak = np.max(np.abs(x))
    if not peak:
        raise ValueError("silence has no normalized similarity")
    return x / peak


def cosine(x, y):
    a = np.linalg.norm(x)
    b = np.linalg.norm(y)
    if not a or not b:
        raise ValueError("undefined cosine")
    return float(np.clip(np.sum((x / a) * (y / b)), -1, 1))


def bands(x, rate):
    """Nonoverlapping 50 ms frames, fixed octave boundaries, square-root energy."""
    width = round(rate * 0.05)
    frames = np.pad(x, (0, -len(x) % width)).reshape(-1, width)
    power = np.abs(np.fft.rfft(frames, axis=1)) ** 2
    # Count both signs of frequency for Parseval energy (except DC and Nyquist).
    power[:, 1:(width + 1) // 2] *= 2
    bins = np.fft.rfftfreq(width, 1 / rate)
    edges = [0, 125, 250, 500, 1000, 2000, 4000, np.inf]
    return np.sqrt(np.stack([power[:, (bins >= lo) & (bins < hi)].sum(axis=1)
                             for lo, hi in zip(edges, edges[1:])], axis=1))


def compare(reference, candidate, rate):
    if not isinstance(rate, int) or rate < 100:
        raise ValueError("expected integer sample rate >= 100 Hz")
    x, y = signal(reference), signal(candidate)
    duration_ratio = len(y) / len(x)
    n = max(len(x), len(y))
    x = np.pad(x, (0, n - len(x)))
    y = np.pad(y, (0, n - len(y)))
    # Fixed full-signal norms prevent perfect scores from tiny overlapping tails.
    limit = min(n - 1, round(0.05 * rate))
    lags = np.arange(-limit, limit + 1)
    scores = correlate(y, x, method="fft")[n - 1 + lags] / (
        np.linalg.norm(x) * np.linalg.norm(y))
    best = np.argmax(scores)
    bx, by = bands(x, rate), bands(y, rate)
    return dict(duration_ratio=duration_ratio, waveform=cosine(x, y),
                spectrum=cosine(abs(np.fft.rfft(x)), abs(np.fft.rfft(y))),
                envelope=cosine(np.linalg.norm(bx, axis=1), np.linalg.norm(by, axis=1)),
                timed_bands=cosine(bx, by),
                best_lag_ms=float(lags[best] * 1000 / rate),
                best_lag_waveform=float(np.clip(scores[best], -1, 1)))


def read(path):
    rate, x = wavfile.read(path)
    if x.dtype == np.uint8:
        x = x.astype(float) - 128
    return rate, signal(x)


def compare_files(reference, candidate):
    rate, x = read(reference)
    other, y = read(candidate)
    if rate != other:
        raise ValueError("WAV sample rates must match")
    return compare(x, y, rate)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reference", type=Path)
    parser.add_argument("candidate", type=Path)
    args = parser.parse_args()
    print(json.dumps(compare_files(args.reference, args.candidate), indent=2, allow_nan=False))
