"""Offline audification of ASCII SLOW5. No sequence or basecaller input."""
import argparse
import hashlib
import itertools
import json
import math
from pathlib import Path
import wave

import numpy as np
from scipy.signal import resample_poly

RATE = 16000
COLUMNS = "#read_id read_group digitisation offset range sampling_rate len_raw_signal raw_signal".split()


def reads(lines):
    """Yield read ID, acquisition rate and calibrated picoamperes."""
    for line in lines:
        if line.startswith("#read_id"):
            if line.split()[:8] != COLUMNS:
                raise ValueError("unexpected SLOW5 columns")
            break
    else:
        raise ValueError("missing ASCII SLOW5 header")

    for line in lines:
        fields = line.rstrip("\r\n").split("\t")
        if len(fields) < 8 or not fields[0]:
            raise ValueError("incomplete read")
        digit, offset, span, rate = map(float, fields[2:6])
        if not all(map(math.isfinite, (digit, offset, span, rate))) or min(digit, span) <= 0:
            raise ValueError("invalid calibration")
        if not rate.is_integer() or not 1 <= rate <= RATE:
            raise ValueError("expected integer sampling rate up to 16 kHz")
        raw = np.array([int(v) for v in fields[7].split(",")], dtype=float)
        if len(raw) != int(fields[6]) or len(raw) < 3:
            raise ValueError("invalid sample count")
        if raw.min() < -32768 or raw.max() > 32767:
            raise ValueError("ADC sample outside int16")
        current = (raw + offset) * (span / digit)
        if not np.isfinite(current).all():
            raise ValueError("invalid calibrated current")
        yield fields[0], int(rate), current


def center(current):
    if np.ptp(current) == 0:
        return np.zeros_like(current)
    return current - current.mean()


def measure(name, rate, current):
    centered = center(current)
    spectrum = abs(np.fft.rfft(centered * np.hanning(len(current)))) ** 2
    frequencies = np.fft.rfftfreq(len(current), 1 / rate)
    spectrum[0] = 0
    total = spectrum.sum()
    return dict(read_id=name, samples=len(current), sample_hz=rate,
                seconds=len(current) / rate, nyquist_hz=rate / 2,
                mean_pa=round(float(current.mean()), 4),
                ac_rms_pa=round(float(centered.std()), 4),
                step_rms_pa=round(float(np.sqrt(np.mean(np.diff(current)**2))), 4),
                fraction_above_500hz=round(float(spectrum[frequencies > 500].sum() / total), 6)
                if total else None)


def render(current, rate, speed):
    """Change the playback clock, then band-limit/resample for WAV players."""
    samples = resample_poly(center(current), RATE, rate * speed)
    peak = np.max(abs(samples))
    if peak:
        samples *= 0.65 / peak
    fade = min(len(samples) // 2, RATE // 200)
    if fade:
        ramp = np.linspace(0, 1, fade)
        samples[:fade] *= ramp
        samples[-fade:] *= ramp[::-1]
    return np.rint(samples * 32767).astype("<i2")


def run(source, out, limit=2):
    if limit < 1:
        raise ValueError("limit must be positive")
    out.mkdir(parents=True, exist_ok=True)
    digest = hashlib.sha256()
    with source.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1048576), b""):
            digest.update(chunk)
    report = dict(source_sha256=digest.hexdigest(), wav_hz=RATE, reads=[])
    with source.open(encoding="utf8") as lines:
        selected = itertools.islice(reads(lines), limit)
        for i, (name, rate, current) in enumerate(selected, 1):
            record = measure(name, rate, current)
            record["audio"] = []
            for speed in (1, 2):
                path = out / f"read{i}-{speed}x.wav"
                audio = render(current, rate, speed)
                with wave.open(str(path), "wb") as wav:
                    wav.setparams((1, 2, RATE, 0, "NONE", "not compressed"))
                    wav.writeframes(audio.tobytes())
                record["audio"].append(dict(file=path.name, frames=len(audio), speed=speed))
            report["reads"].append(record)
    if not report["reads"]:
        raise ValueError("no reads")
    (out / "report.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("--limit", type=int, default=2)
    args = parser.parse_args()
    run(args.source, args.out, args.limit)
