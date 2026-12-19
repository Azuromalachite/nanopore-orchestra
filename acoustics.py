"""Measure acoustic features of the ten pinned reads, with no basecalling."""
import argparse
import io
import itertools
import json
from pathlib import Path

import numpy as np
from scipy.io import wavfile
from scipy.ndimage import gaussian_filter1d
from scipy.spatial.distance import cdist

from orchestra import reads
from recordings import MANIFEST, audit, verified

RATE = 4000
EDGES = [20, 50, 100, 200, 400, 800, 1600, 2000]
SEED = 20261220
DRAWS = 999


def spectrum(x):
    """One row per nonoverlapping 250 ms frame, 4 Hz spacing."""
    frames = np.asarray(x, float).reshape(-1, 1000)
    z = (frames - frames.mean(axis=1, keepdims=True)) * np.hanning(1000)
    return abs(np.fft.rfft(z, axis=1)) ** 2


def timbre(x):
    p = spectrum(x).mean(axis=0)
    f = np.arange(len(p)) * 4
    use = (f >= EDGES[0]) & (f < EDGES[-1])
    p, f = p[use], f[use]
    if p.sum() <= 0 or not np.isfinite(p).all():
        raise ValueError("no measurable spectrum")
    p /= p.sum()
    bands = np.histogram(f, bins=EDGES, weights=p)[0].clip(min=0)
    return dict(bands=bands, centroid_hz=float(p @ f),
                rolloff85_hz=int(f[np.searchsorted(p.cumsum(), .85)]),
                flatness=float(np.exp(np.log(np.maximum(p, 1e-30)).mean()) * len(p)))


def harmonics(x):
    """First 4 ms of a half, repeated as one cycle, omitting DC and Nyquist."""
    a = x[:16] - np.mean(x[:16])
    coeff = np.fft.rfft(a)[1:8]
    if not np.any(abs(coeff)):
        raise ValueError("constant wavetable")
    return coeff / np.linalg.norm(coeff)


def pooled(x):
    """Pool harmonic energy over all 125 disjoint four-millisecond windows."""
    power = (abs(np.fft.rfft(x.reshape(-1, 16), axis=1)[:, 1:8])**2).sum(axis=0)
    if not power.sum():
        raise ValueError("no harmonic power")
    return power / power.sum()


def note(x):
    phase = 2 * np.pi * 440 * np.arange(16000) / 16000
    y = sum((c * np.exp(1j * k * phase)).real
            for k, c in enumerate(harmonics(x), 1))
    fade = np.sin(np.linspace(0, np.pi/2, 400))**2
    y[:400] *= fade
    y[-400:] *= fade[::-1]
    return np.rint(y * 8000).astype("<i2")


def line_test(power):
    """Maximize the weakest frame's three-bin power fraction over 80–800 Hz."""
    band = power[..., 19:202]
    total = band.sum(axis=-1, keepdims=True)
    if np.any(total <= 0):
        raise ValueError("no power in pitch search band")
    fractions = (band[..., :-2] + band[..., 1:-1] + band[..., 2:]) / total
    return fractions.min(axis=-2)


def pitch(x, rng, draws=DRAWS):
    power = spectrum(x)
    observed = line_test(power)
    j = int(observed.argmax())
    # Fit a smooth background, then rerun the entire frequency search in each draw.
    background = gaussian_filter1d(power, 8, axis=1)
    maxima = []
    for start in range(0, draws, 32):
        white = rng.standard_normal((min(32, draws-start), len(power), 1000))
        z = np.fft.irfft(np.fft.rfft(white, axis=-1) * np.sqrt(background), axis=-1)
        null = spectrum(z).reshape(len(white), *power.shape)
        maxima.extend(line_test(null).max(axis=-1))
    return dict(candidate_hz=4*(20+j), persistence=observed[j],
                null95=np.quantile(maxima, .95),
                p=(1 + np.count_nonzero(maxima >= observed[j])) / (1 + draws))


def spike_check(x, index):
    """Inject a known line into a copy of the original current at three RMS levels."""
    t = np.arange(RATE) / RATE
    sine = np.sqrt(2) * np.sin(2 * np.pi * 440 * t)
    filtered = np.fft.rfft(x)
    filtered[:80] = 0
    filtered[801:] = 0
    rms = np.std(np.fft.irfft(filtered))
    results = []
    for offset, ratio in enumerate((.25, .50, 1.0), 1):
        result = pitch(x + ratio * rms * sine, np.random.default_rng(SEED + index + 100*offset))
        results.append(dict(rms_ratio=ratio, **result))
    return results


def match(a, b, runs):
    """Hellinger distance, plus an exact within-run relabeling test."""
    dist = cdist(np.sqrt(a), np.sqrt(b)) / np.sqrt(2)
    true = np.diag(dist)
    top = np.isclose(dist, dist.min(axis=1, keepdims=True), atol=1e-12, rtol=0)
    credit = np.diag(top) / top.sum(axis=1)
    groups = [np.flatnonzero(np.array(runs) == r) for r in sorted(set(runs))]
    if min(map(len, groups)) < 2:
        raise ValueError("each run needs competing reads")
    order = np.concatenate(groups)
    null = np.array([np.mean(dist[order, np.concatenate(choice)])
                     for choice in itertools.product(*(itertools.permutations(g) for g in groups))])
    other = [dist[i, g[g != i]].mean() for g in groups for i in g]
    return dict(mean_self=true.mean(), mean_other_same_run=np.mean(other),
                top1_credit=credit.sum(), n_permutations=len(null),
                p_within_run=np.mean(null <= true.mean() + 1e-12),
                per_read_distance=true, top1_per_read=credit)


def holm(p):
    order = np.argsort(p)
    adjusted = np.zeros(len(p))
    adjusted[order] = np.minimum(1, np.maximum.accumulate(
        np.asarray(p)[order] * np.arange(len(p), 0, -1)))
    return adjusted


def clean(x):
    if isinstance(x, dict):
        return {k: clean(v) for k, v in x.items()}
    if isinstance(x, (list, np.ndarray)):
        return [clean(v) for v in x]
    return round(float(x), 7) if isinstance(x, (float, np.floating)) else x


def analyze(root):
    manifest = json.loads(MANIFEST.read_text())
    # Reuse sample rate, length, duplicate and integrity checks from the recording audit.
    checked = audit(root)["reads"]
    rows, runs, run_ids, clips = [], [], [], []
    for item in manifest["files"]:
        data = verified(root, manifest["commit"], item, False)
        ids = next(line.split("\t")[1:] for line in data.splitlines()
                   if line.startswith("@run_id\t"))
        if len(ids) != 1 or ids[0] in ("", "."):
            raise ValueError("expected one identified run per file")
        if ids[0] not in run_ids:
            run_ids.append(ids[0])
        for name, rate, x in reads(io.StringIO(data)):
            index = len(rows)
            ref = checked[index]
            if name != ref["read_id"] or rate != RATE:
                raise ValueError("unexpected source order or clock")
            clip = x[ref["middle_start"]:ref["middle_start"] + RATE]
            runs.append(run_ids.index(ids[0])+1)
            halves = np.split(clip, 2)
            clips.extend([note(h) for h in halves])
            rows.append(dict(read=name, run=runs[-1], whole=timbre(clip),
                             halves=[timbre(h) for h in halves],
                             loop_power=[abs(harmonics(h))**2 for h in halves],
                             pooled_power=[pooled(h) for h in halves],
                             pitch=pitch(clip, np.random.default_rng(SEED + index)),
                             positive_controls=spike_check(clip, index)))
    for row, adj in zip(rows, holm([r["pitch"]["p"] for r in rows])):
        row["pitch"]["holm_p"] = adj
    for level in range(3):
        controls = [row["positive_controls"][level] for row in rows]
        for control, adj in zip(controls, holm([entry["p"] for entry in controls])):
            control["holm_p"] = adj
    comparisons = {}
    for name in ("bands", "loop_power", "pooled_power"):
        sides = [[r["halves"][i]["bands"] if name == "bands" else r[name][i]
                  for r in rows] for i in (0, 1)]
        comparisons[name] = match(*sides, runs)
    report = dict(commit=manifest["commit"], band_edges_hz=EDGES, draws=DRAWS,
                  seed=SEED, reads=rows, comparisons=comparisons)
    gap = np.zeros(4000, dtype="<i2")
    audio = np.concatenate([np.concatenate([clip, gap]) for clip in clips])[:-len(gap)]
    return clean(report), audio


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    result, audio = analyze(args.cache)
    args.output.mkdir(exist_ok=True, parents=True)
    (args.output / "acoustics.json").write_text(
        json.dumps(result, allow_nan=False, indent=2) + "\n", encoding="utf8")
    wavfile.write(args.output / "paired-notes.wav", 16000, audio)
