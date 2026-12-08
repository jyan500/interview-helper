"""Helpers shared by more than one router: the tool-envelope -> HTTP mapping, the job guard, and
speech-to-text (used by /api/transcribe and /api/answer/voice)."""
from __future__ import annotations

import os
import time

from fastapi import HTTPException, UploadFile
from openai import AsyncOpenAI

from auth import require_ownership
from perf import log_perf
from tools.jobs import get_job

# The STT model. whisper-1 and the gpt-4o-*-transcribe family shut down 2027-02-26 (OpenAI
# deprecations page); gpt-transcribe is the listed drop-in: same /v1/audio/transcriptions call
# shape, $0.0045/min vs whisper's $0.006.
STT_MODEL = "gpt-transcribe"

# The largest recording we'll send for transcription, in megabytes.
STT_MAX_MEGABYTES = 10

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


async def transcribe_audio(audio: UploadFile) -> str:
    """Transcribe one recorded answer (the browser's MediaRecorder blob) and return its text, stripped.
    An empty upload is "" with no API call; over STT_MAX_MEGABYTES is a 413.

    Callers are wallet-gated routes (require_user): every call is a paid OpenAI run.
    """
    data = await audio.read()
    if len(data) == 0:
        return ""
    if len(data) / (1024**2) > STT_MAX_MEGABYTES:
        raise HTTPException(status_code=413, detail="Audio file is too large to transcribe")

    # The file arg takes a (filename, bytes, content_type) tuple. The filename's extension is how the
    # API infers the container, so keep the browser's (e.g. "answer.webm").
    started = time.perf_counter()
    result = await get_openai_client().audio.transcriptions.create(
        model=STT_MODEL,
        file=(audio.filename or "answer.webm", data, audio.content_type or "audio/webm"),
        language="en",
    )
    log_perf("transcribe: model=%s stt=%.2fs bytes=%s", STT_MODEL, time.perf_counter() - started, len(data))
    return result.text.strip()


def envelope_result(result: dict, key: str | None = None):
    """Map an {"ok", "error"} tool envelope (tools/background, tools/custom_questions) onto HTTP:
    not_found -> 404, any other error -> 400."""
    if not result["ok"]:
        status = 404 if result["error"] == "not_found" else 400
        raise HTTPException(status_code=status, detail=result["error"])
    return result[key] if key else result


async def owned_job(job_id: str, user_id: str) -> dict:
    """The shared guard for the single-job routes: exists (404) -> owns (403). Returns the job dict."""
    found = await get_job(job_id)
    if found["status"] != "ok":
        raise HTTPException(status_code=404, detail="unknown job")
    require_ownership(found["profile_id"], user_id)
    return found["job"]
