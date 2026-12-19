"""Finite-record sinusoid projections for complete, equal-length blocks."""
import json
import numpy as np

from benchmark import block_limit


def retention(f, rate, width, count, phase=0.0):
    """Return continuous and discrete ratios of phase-mean energies plus exact ratios."""
    if not (0 < f < rate / 2 and np.isfinite(rate) and np.isfinite(phase)):
        raise ValueError("use a finite phase and a tone strictly below Nyquist")
    if any(not isinstance(n, int) or n < 1 for n in (width, count)) or width * count < 2:
        raise ValueError("use complete blocks covering at least two samples")
    q = f / rate
    gain = np.sinc(width * q)
    discrete = gain / np.sinc(q)
    step = 2 * np.pi * q
    starts = phase + step * width * np.arange(count)
    # Double-angle moments at block midpoints give mean squared block amplitudes.
    c2 = np.mean(np.cos(2 * starts + width * step))
    d2 = np.mean(np.cos(2 * starts + (width - 1) * step))
    # Normalize by actual mean-square tone energy over the finite window.
    continuous_den = 1 - np.sinc(2 * width * q) * c2
    discrete_den = 1 - np.sinc(2 * width * q) / np.sinc(2 * q) * d2
    if min(continuous_den, discrete_den) < 1e-12:
        raise ValueError("ill-conditioned tone energy")
    return dict(continuous_mean=gain**2, discrete_mean=discrete**2,
                continuous_fixed=gain**2 * (1 - c2) / continuous_den,
                discrete_fixed=discrete**2 * (1 - d2) / discrete_den)


def sweep():
    rate, width, count = 16000, 40, 400
    t = np.arange(width * count) / rate
    rows = []
    for f in (100, 200, 400, 440, 999.75, 1000, 1001, 2600):
        result = retention(f, rate, width, count)
        errors = []
        for phi in np.arange(32) * np.pi / 32:
            ratio = retention(f, rate, width, count, phi)["discrete_fixed"]
            direct = block_limit(np.sin(2 * np.pi * f * t + phi), width)
            errors.append(abs(ratio - direct))
        rows.append(dict(hz=f, **{k: round(float(v), 10) for k, v in result.items()},
                         max_absolute_error=float(f"{max(errors):.3g}")))
    return dict(rate=rate, width=width, blocks=count, phases_checked=32, rows=rows)


if __name__ == "__main__":
    print(json.dumps(sweep(), indent=2, allow_nan=False))
