import queue
import sys
from dataclasses import dataclass
from functools import cache

import numpy
import sounddevice

from quackalog.core.background import in_thread
from quackalog.core.settings import VOICE_LANGUAGE, WHISPER_MODEL
from quackalog.duck.config import CHUNK_FRAMES, SAMPLE_RATE

DOWNLOADING = "I'm downloading my speech model, just this once. Keep talking, and click me when you've finished."


# Offline speech to text with Whisper, so voice costs nothing and stays on this laptop.
# The mic drops audio chunks into `audio`; a background thread loads the model while you talk,
# then transcribes everything once the mic stops (None ends the audio) and puts the text in `heard`.
# `heard` gets None instead of text if the mic or the model fails.
@dataclass
class Listening:
    mic: sounddevice.RawInputStream
    audio: queue.Queue


def is_downloaded():
    from faster_whisper import download_model
    try:
        return bool(download_model(WHISPER_MODEL, local_files_only=True))
    except OSError:
        return False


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
    segments, _ = model.transcribe(to_samples(raw), language=VOICE_LANGUAGE, vad_filter=True)
    return " ".join(segment.text.strip() for segment in segments)


def transcribe_into(audio, heard, tell):
    try:
        if not is_downloaded():
            tell(DOWNLOADING)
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


# None when there is no mic to listen with. `tell` shows a line while you talk.
def start_listening(heard, tell):
    audio = queue.Queue()
    try:
        mic = open_mic(audio)
    except sounddevice.PortAudioError as error:
        print(f"No mic: {error}", file=sys.stderr)
        heard.put(None)
        return None
    in_thread(transcribe_into, audio, heard, tell)
    return Listening(mic, audio)


def stop_listening(listening):
    listening.mic.stop()
    listening.mic.close()
    listening.audio.put(None)
