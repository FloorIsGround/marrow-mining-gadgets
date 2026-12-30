#!/usr/bin/env python3
"""Check the three laser effects in a private mc-driver --audio-wav capture.

Optional test dependencies are NumPy and ffmpeg. This reads only a local
capture and the three shipped effects. It produces no audio or media files.
"""

import argparse
import subprocess
from pathlib import Path

import numpy as np

SOUNDS = Path(__file__).resolve().parents[1] / "mod/assets/mininggadgets/sounds"
RATE = 12000
PREFIX = 7000


def samples(path: Path):
    pcm = subprocess.check_output(
        [
            "ffmpeg",
            "-threads",
            "1",
            "-nostdin",
            "-loglevel",
            "error",
            "-i",
            str(path.resolve()),
            "-ar",
            str(RATE),
            "-ac",
            "1",
            "-f",
            "f32le",
            "-",
        ]
    )
    return np.frombuffer(pcm, dtype="<f4").astype("f8")


def check(capture: Path):
    audio = samples(capture)
    if len(audio) < PREFIX or not np.isfinite(audio).all():
        raise SystemExit("Invalid recording or too short")
    length = 1 << (len(audio) + PREFIX - 1).bit_length()
    spectrum = np.fft.rfft(audio, length)
    energy = np.cumsum(np.r_[0.0, audio**2])
    success = True
    for name in ("mining_laser_start2", "mining_laser_loop", "mining_laser_end2"):
        effect = samples(SOUNDS / (name + ".ogg"))[:PREFIX]
        n = len(effect)
        if not n:
            raise SystemExit(f"Empty effect {name}")
        # Search all complete windows. Each window gets its own gain
        # normalization so a loud unrelated sound cannot win on volume.
        dot = np.fft.irfft(spectrum * np.conj(np.fft.rfft(effect, length)))
        power = energy[n:] - energy[:-n]
        norms = np.sqrt((np.sum(effect**2) * power).clip(1e-12))
        scores = dot[: len(power)] / norms
        best = int(scores.argmax())
        print(f"{name} at {best / RATE:.3f} s, correlation {scores[best]:.6f}")
        if not scores[best] >= 0.95:
            success = False
    if not success:
        raise SystemExit("No clear match for one or more effects")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("capture", type=Path)
    check(parser.parse_args().capture)
