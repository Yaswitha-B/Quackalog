import asyncio
import queue
import sys
import threading
from dataclasses import dataclass

import sounddevice
from aws_sdk_transcribe_streaming import AsyncTranscribeStreamingClient, AsyncTranscribeStreamingConfig
from aws_sdk_transcribe_streaming.models import AudioEvent, AudioStreamAudioEvent, LanguageCode, MediaEncoding
from smithy_http.aio.crt import AWSCRTHTTPClient

from quackalog.core.settings import AWS_REGION
from quackalog.duck.config import CHUNK_FRAMES, SAMPLE_RATE, TRANSCRIBE_TIMEOUT_S
from quackalog.store.db import session


# The mic thread drops audio chunks into `audio`; a background thread streams them to
# Amazon Transcribe and puts the final text into `heard` when the mic stops (None ends the stream).
# `heard` gets None instead of text when Transcribe can't be reached.
# The Transcribe SDK can't read `aws login` sessions, so boto3 hands it plain keys.
@dataclass
class Listening:
    mic: sounddevice.RawInputStream
    audio: queue.Queue


def aws_keys():
    keys = session().get_credentials().get_frozen_credentials()
    return {"aws_access_key_id": keys.access_key, "aws_secret_access_key": keys.secret_key,
            "aws_session_token": keys.token}


async def make_client():
    config = await AsyncTranscribeStreamingConfig.resolve(region=AWS_REGION, transport=AWSCRTHTTPClient(),
                                                          **aws_keys())
    return AsyncTranscribeStreamingClient(config=config)


async def send_audio(stream, audio):
    try:
        while (chunk := await asyncio.to_thread(audio.get)) is not None:
            await stream.input_stream.send(AudioStreamAudioEvent(value=AudioEvent(audio_chunk=chunk)))
    finally:
        await stream.input_stream.close()


def final_text(event):
    transcript = event.value.transcript
    results = transcript.results if transcript else None
    return " ".join(r.alternatives[0].transcript for r in results or [] if not r.is_partial and r.alternatives)


async def collect_text(stream):
    _, output = await stream.await_output()
    parts = [final_text(event) async for event in output]
    return " ".join(part for part in parts if part)


async def transcribe(audio):
    async with await make_client() as client:
        stream = await client.start_stream_transcription(language_code=LanguageCode.EN_US,
                                                         media_sample_rate_hertz=SAMPLE_RATE,
                                                         media_encoding=MediaEncoding.PCM)
        async with stream:
            _, text = await asyncio.gather(send_audio(stream, audio), collect_text(stream))
    return text


def transcribe_into(audio, heard):
    try:
        heard.put(asyncio.run(asyncio.wait_for(transcribe(audio), TRANSCRIBE_TIMEOUT_S)))
    except Exception as error:
        print(f"Transcribe failed: {error}", file=sys.stderr)
        heard.put(None)


def open_mic(audio):
    mic = sounddevice.RawInputStream(samplerate=SAMPLE_RATE, channels=1, dtype="int16", blocksize=CHUNK_FRAMES,
                                     callback=lambda data, frames, time, status: audio.put(bytes(data)))
    mic.start()
    return mic


def start_listening(heard):
    audio = queue.Queue()
    threading.Thread(target=transcribe_into, args=(audio, heard), daemon=True).start()
    return Listening(open_mic(audio), audio)


def stop_listening(listening):
    listening.mic.stop()
    listening.mic.close()
    listening.audio.put(None)
