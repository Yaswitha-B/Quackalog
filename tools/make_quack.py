"""Draws the duck's quack from sine waves, so the sound is our own. Run: python tools/make_quack.py"""
import math
import struct
import wave
from pathlib import Path

QUACK_PATH = Path(__file__).parents[1] / "quackalog" / "duck" / "assets" / "quack.wav"
RATE = 44_100
VOLUME = 0.15
WAKE_UP_SECONDS = 0.5  # Bluetooth headphones miss the first moment of a sound
OVERTONES = (1.0, 0.45, 0.22, 0.08)


# A quack rises quickly, then falls.
def pitch_at(progress, top):
    return top * (0.8 + 0.2 * math.sin(math.pi * progress ** 0.6)) * (1 - 0.15 * progress)


# Fades in and out, so there is no click at either end.
def loudness_at(progress):
    return math.sin(math.pi * progress ** 0.6) ** 2


# The overtones open and close like a beak: "wah".
def tone_at(turn, openness):
    parts = [strength * openness ** number * math.sin(2 * math.pi * (number + 1) * turn)
             for number, strength in enumerate(OVERTONES)]
    return sum(parts) / sum(OVERTONES)


def chirp(seconds, top):
    samples = []
    turn = 0
    count = int(RATE * seconds)
    for index in range(count):
        progress = index / count
        turn += pitch_at(progress, top) / RATE
        loudness = loudness_at(progress)
        samples.append(loudness * tone_at(turn, loudness))
    return samples


def silence(seconds):
    return [0] * int(RATE * seconds)


def at_volume(samples):
    loudest = max(map(abs, samples))
    return [round(sample / loudest * VOLUME * 32767) for sample in samples]


def save(samples):
    with wave.open(str(QUACK_PATH), "wb") as file:
        file.setnchannels(1)
        file.setsampwidth(2)
        file.setframerate(RATE)
        file.writeframes(struct.pack(f"<{len(samples)}h", *samples))


if __name__ == "__main__":
    save(at_volume(silence(WAKE_UP_SECONDS) + chirp(0.15, 720) + silence(0.06) + chirp(0.19, 660) + silence(0.1)))
