"""The voice edge adapters, server side: speech-to-text in, text-to-speech out.

The interview loop never learns that an answer was spoken or that a reply was read aloud: these two
routes are the whole server-side cost of voice. Both spend money on the caller's behalf, so both are
wallet-gated behind require_user.
"""
from __future__ import annotations

import logging
import os
import time
from collections.abc import AsyncGenerator
from contextlib import aclosing

import httpx
from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from fastapi.responses import StreamingResponse
from google import genai
from google.genai import errors as genai_errors
from google.genai import types as genai_types
from openai import AsyncOpenAI
from pydantic import BaseModel

from auth import require_user
from perf import log_perf

router = APIRouter(tags=["audio"])

# uvicorn's logger, so a failed TTS call shows up beside its request line.
log = logging.getLogger("uvicorn.error")


# Phase F — the /api/tts request. Unlike /api/transcribe (whose request is raw multipart audio,
# so it has no BaseModel), TTS goes the OTHER way: a plain JSON body carrying the text to speak.
class TtsRequest(BaseModel):
    text: str


# ===========================================================================
# WORKED EXAMPLE — POST /api/transcribe : the robust-STT INPUT edge adapter, server side.
#
# THE THESIS, ONE MORE TIME: the browser's built-in Web Speech API was swapped for a pipeline
# we own — capture in the browser, transcribe HERE. The interview loop (routers/interviews.py) never learns
# which STT produced the text; `record_answer`, the agent, the transcript are all untouched.
# This route is the entire server-side cost of that swap: audio bytes in, text out.
#
# Why CLOUD Whisper (OpenAI) and not self-hosted faster-whisper? Deployability. Self-hosting
# means a GPU (or slow CPU), a multi-GB model in RAM, and a concurrency queue. Proxying one
# HTTP call to OpenAI keeps THIS server a thin, deploy-friendly relay — same $/min tradeoff
# an interview coach happily makes. The seam is identical either way (that's the point): the
# body of this function is the ONLY thing that would change to go self-hosted.

# Lazy singleton: AsyncOpenAI() reads OPENAI_API_KEY from the env (loaded by pydantic_agent's
# load_dotenv, which grading.py's import chain triggers). Built on first use, not at module
# load, so the app still boots for the text-only flow if the key isn't set yet — you only hit
# the error when you actually transcribe. AsyncOpenAI so the call `await`s without blocking
# the event loop.
_openai_client: AsyncOpenAI | None = None


def get_openai_client() -> AsyncOpenAI:
    global _openai_client
    if _openai_client is None:
        if not os.environ.get("OPENAI_API_KEY"):
            raise HTTPException(status_code=500, detail="OPENAI_API_KEY is not set in server/.env")
        _openai_client = AsyncOpenAI()
    return _openai_client


# add `user_id: str = Depends(require_user)` here too, and note this one is
# NOT about protecting data: there's no row and no owner, so there's nothing to authorize.
# It's about protecting your WALLET. An open transcribe endpoint is a stranger's free
# Whisper account billed to your OPENAI_API_KEY, found by anyone who scans your deployed
# origin. Any route that spends money on someone's behalf needs to know whose behalf.
# (`user_id` will be unused in the body — that's fine and normal for a gate. /api/tts gets the
# same treatment for the same reason.)
# The STT model. whisper-1 and the gpt-4o-*-transcribe family shut down 2027-02-26 (OpenAI
# deprecations page); gpt-transcribe is the listed drop-in: same /v1/audio/transcriptions call
# shape, $0.0045/min vs whisper's $0.006.
STT_MODEL = "gpt-transcribe"


@router.post("/transcribe")
async def transcribe(
    audio: UploadFile = File(...),
    user_id: str = Depends(require_user)
) -> dict:
    # The browser records ONE utterance (MediaRecorder -> a webm/opus Blob) and POSTs it as
    # multipart form-data under the field name "audio". FastAPI hands it to us as an UploadFile.
    data = await audio.read()

    if len(data) == 0:
        return {"text": ""}

    megabytes = len(data) / (1024**2)   # data is bytes -> len() IS the payload size in bytes
    if megabytes > 10:
        raise HTTPException(status_code=413, detail="Audio file is too large to transcribe")

    # The file arg takes a (filename, bytes, content_type) tuple. The filename's extension
    # is how the API infers the container, so keep the browser's (e.g. "answer.webm").
    started = time.perf_counter()
    result = await get_openai_client().audio.transcriptions.create(
        model=STT_MODEL,
        file=(audio.filename or "answer.webm", data, audio.content_type or "audio/webm"),
        language="en"
    )
    log_perf("transcribe: model=%s stt=%.2fs bytes=%s", STT_MODEL, time.perf_counter() - started, len(data))

    # Same shape the client's onResult(text) expects — mirrors the Web Speech path's output.
    return {"text": result.text}


# ===========================================================================
# POST /api/tts : the neural-TTS OUTPUT edge adapter, server side. Text in, audio out, STREAMED.
#
# The mirror of /api/transcribe: the interview loop never learns that the interviewer's turn was spoken.
# Gemini sends audio as it's synthesized and we forward each piece, so the browser starts playing after
# the FIRST piece instead of after the whole clip.
#
# The body is headerless PCM: 24 kHz, 16-bit signed little-endian, mono. client/src/voice/pcmClip.ts
# plays exactly that (TTS_SAMPLE_RATE in constants.ts), so a new model must produce the same format.
#
# Why Gemini: OpenAI shuts down every /v1/audio/speech model (tts-1 included) on 2027-01-06.
TTS_MODEL = "gemini-3.8-flash-lite-tts"
TTS_VOICE = "Charon"    # any prebuilt Gemini voice: Kore, Aoede, Puck, ...
TTS_MAX_CHARS = 4096
# A ceiling on one clip's cost. Audio is 25 tokens a second, so this is about 5 minutes of speech,
# more than TTS_MAX_CHARS takes to read.
TTS_MAX_OUTPUT_TOKENS = 8192

# Lazy singleton, for the same reason as get_openai_client: the text-only flow never needs it.
_gemini_client: genai.Client | None = None


def get_gemini_client() -> genai.Client:
    global _gemini_client
    if _gemini_client is None:
        if not os.environ.get("GEMINI_API_KEY"):
            raise HTTPException(status_code=500, detail="GEMINI_API_KEY is not set in server/.env")
        _gemini_client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
    return _gemini_client


async def synthesize(client: genai.Client, text: str) -> AsyncGenerator[bytes]:
    """Yield `text` as PCM pieces, as Gemini produces them."""
    stream = await client.aio.models.generate_content_stream(
        model=TTS_MODEL,
        contents=text,
        config=genai_types.GenerateContentConfig(
            response_modalities=["AUDIO"],
            max_output_tokens=TTS_MAX_OUTPUT_TOKENS,
            speech_config=genai_types.SpeechConfig(
                voice_config=genai_types.VoiceConfig(
                    prebuilt_voice_config=genai_types.PrebuiltVoiceConfig(voice_name=TTS_VOICE)
                )
            ),
        ),
    )
    # aclosing: when the browser hangs up mid-clip, close the Gemini stream too
    async with aclosing(stream):
        async for chunk in stream:
            # some chunks carry no audio (e.g. one that only holds the finish reason)
            for part in chunk.parts or []:
                if part.inline_data and part.inline_data.data:
                    yield part.inline_data.data


@router.post("/tts")
async def tts(
    req: TtsRequest,
    user_id: str = Depends(require_user),
) -> StreamingResponse:
    text = req.text.strip()

    if len(text) == 0:
        raise HTTPException(status_code=400, detail="No text found")

    if len(text) > TTS_MAX_CHARS:
        raise HTTPException(status_code=413, detail="Text is too long to process")

    # 1. Wait for the first piece BEFORE responding. The status can't change once the body has started,
    #    so this is what lets a Gemini failure reach the client as a real 502.
    started = time.perf_counter()
    audio = synthesize(get_gemini_client(), text)
    try:
        first = await anext(audio, None)
    except (genai_errors.APIError, httpx.HTTPError) as exc:
        log.warning("tts failed: %s", exc)
        raise HTTPException(status_code=502, detail="could not synthesize speech") from exc
    if first is None:
        raise HTTPException(status_code=502, detail="speech synthesis returned no audio")
    first_byte = time.perf_counter() - started

    # 2. Forward that piece, then the rest as they arrive. A failure from here on breaks the connection,
    #    and the client plays what it already has.
    async def body() -> AsyncGenerator[bytes]:
        sent = len(first)
        async with aclosing(audio):
            yield first
            async for piece in audio:
                sent += len(piece)
                yield piece
        log_perf("tts: first_byte=%.2fs total=%.2fs chars=%s bytes=%s",
                 first_byte, time.perf_counter() - started, len(text), sent)

    return StreamingResponse(body(), media_type="audio/pcm")
