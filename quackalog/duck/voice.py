import queue
import sys
from dataclasses import dataclass
from functools import cache

import numpy
import sounddevice

from quackalog.core.background import in_thread
from quackalog.duck.config import CHUNK_FRAMES, SAMPLE_RATE, WHISPER_MODEL


# Offline speech to text with Whisper, so voice works on the free AWS plan.
# The mic drops audio chunks into `audio`; a background thread loads the model while you talk,
# then transcribes everything once the mic stops (None ends the audio) and puts the text in `heard`.
# `heard` gets None instead of text if the mic or the model fails.
@dataclass
class Listening:
    mic: sounddevice.RawInputStream
    audio: queue.Queue


# Imported here, so a laptop that can't run Whisper still gets a duck you can type to.
@cache
def load_model():
    from faster_whisper import WhisperModel
    return WhisperModel(WHISPER_MODEL, device="cpu", compute_type="int8")


def collect_audio(audio):
    return b"".join(iter(audio.get, None))


def to_samples(raw):
    return numpy.frombuffer(raw, dtype=numpy.int16).astype(numpy.float32) / 32768


def transcribe(model, raw):
    segments, _ = model.transcribe(to_samples(raw), language="en", vad_filter=True)
    return " ".join(segment.text.strip() for segment in segments)


def transcribe_into(audio, heard):
    try:
        model = load_model()
        heard.put(transcribe(model, collect_audio(audio)))
    except Exception as error:
        print(f"Voice failed: {error}", file=sys.stderr)
        heard.put(None)


def open_mic(audio):
    mic = sounddevice.RawInputStream(samplerate=SAMPLE_RATE, channels=1, dtype="int16", blocksize=CHUNK_FRAMES,
                                     callback=lambda data, frames, time, status: audio.put(bytes(data)))
    mic.start()
    return mic


# None when there is no mic to listen with.
def start_listening(heard):
    audio = queue.Queue()
    try:
        mic = open_mic(audio)
    except sounddevice.PortAudioError as error:
        print(f"No mic: {error}", file=sys.stderr)
        heard.put(None)
        return None
    in_thread(transcribe_into, audio, heard)
    return Listening(mic, audio)


def stop_listening(listening):
    listening.mic.stop()
    listening.mic.close()
    listening.audio.put(None)
