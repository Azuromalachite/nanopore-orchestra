"""P1 controls and conditional bounds. Run from the repository root."""
import json
from pathlib import Path
from scipy.signal import resample_poly

import numpy as np

from fidelity import compare, read, signal

ROOT = Path(__file__).parent / "examples"
RATE = 16000


def retained(x, approximation):
    """Energy fraction for an orthogonal projection."""
    return float(np.sum(approximation**2) / np.sum(x**2))


def band_limit(x, rate, cutoff):
    x = signal(x)
    if not 0 < cutoff <= rate / 2:
        raise ValueError("cutoff outside Nyquist interval")
    spec = np.fft.rfft(x)
    spec[np.fft.rfftfreq(len(x), 1 / rate) >= cutoff] = 0
    return retained(x, np.fft.irfft(spec, n=len(x)))


def block_limit(x, width):
    x = signal(x)
    if not isinstance(width, int) or width < 1 or len(x) % width:
        raise ValueError("expected complete positive-width blocks")
    blocks = x.reshape(-1, width)
    return retained(x, np.repeat(blocks.mean(axis=1), width))


def jitter(frequency, sigma_s, rng):
    if frequency <= 0 or sigma_s < 0:
        raise ValueError("invalid frequency or jitter")
    spread = 2 * np.pi * frequency * sigma_s
    values = np.cos(rng.normal(0, spread, 100000))
    return dict(expected=float(np.exp(-spread**2 / 2)), simulated=float(values.mean()),
                standard_error=float(values.std(ddof=1) / np.sqrt(len(values))))


def motif():
    # Four distinct notes of equal duration. Integer cycles per note.
    t = np.arange(RATE // 4) / RATE
    return np.concatenate([np.sin(2 * np.pi * f * t) for f in (320, 640, 1280, 320)])


def experiment():
    x = motif()
    delay = RATE // 100
    rng = np.random.default_rng(20261219)
    controls = dict(identity=x, inverted=-x, reversed=x[::-1],
                    delayed_10ms=np.pad(x, (delay, 0))[:len(x)],
                    stretch_1pct=resample_poly(x, 101, 100), double_speed=x[::2],
                    noise=rng.normal(size=len(x)))
    results = {name: compare(x, y, RATE) for name, y in controls.items()}
    for i in (1, 2):
        rate, original = read(ROOT / f"read{i}-1x.wav")
        other, fast = read(ROOT / f"read{i}-2x.wav")
        if rate != other:
            raise ValueError("fixture rates differ")
        results[f"read{i}_reversed"] = compare(original, original[::-1], rate)
        results[f"read{i}_double_speed"] = compare(original, fast, rate)

    t = np.arange(RATE) / RATE
    targets = {"motif": x, "mixed_440_2600": np.sin(2*np.pi*440*t) + np.sin(2*np.pi*2600*t)}
    targets.update({f"tone_{f}": np.sin(2*np.pi*f*t) for f in (100, 440, 1000, 2600)})
    limits = {name: dict(below_2000hz=band_limit(y, RATE, 2000),
                         blocks_400hz=block_limit(y, 40),
                         blocks_800hz=block_limit(y, 20))
              for name, y in targets.items()}
    timing = {str(f): jitter(f, 0.00025, rng) for f in (100, 440, 1000, 2000)}
    return dict(comparisons=results, retained_energy=limits, jitter_250us=timing)


def rounded(obj):
    if isinstance(obj, dict):
        return {k: rounded(v) for k, v in obj.items()}
    return round(obj, 6)


if __name__ == "__main__":
    print(json.dumps(rounded(experiment()), indent=2, allow_nan=False))
