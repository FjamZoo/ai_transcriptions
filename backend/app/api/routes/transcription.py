from __future__ import annotations

import logging
import os
import re
import tempfile
from enum import Enum
from pathlib import Path

from fastapi import APIRouter, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse, JSONResponse

from app.core.config import settings
from app.services.audio_cache import audio_cache
from app.services.transcription import transcription_service

logger = logging.getLogger(__name__)

router = APIRouter()


class TaskType(str, Enum):
    TRANSCRIBE = "transcribe"
    TRANSLATE = "translate"


@router.post("/transcribe")
async def transcribe_audio(
    audio: UploadFile = File(default=...),  # pyright: ignore[reportCallInDefaultInitializer]
    language: str | None = Form(default=None),  # pyright: ignore[reportCallInDefaultInitializer]
    task: TaskType = Form(default=TaskType.TRANSCRIBE),  # pyright: ignore[reportCallInDefaultInitializer]
    initial_prompt: str | None = Form(default=None, max_length=500),  # pyright: ignore[reportCallInDefaultInitializer]
) -> JSONResponse:
    if language and not re.match(r"^[a-z]{2}$", language.lower()):
        raise HTTPException(
            status_code=400,
            detail=f"Invalid language code: {language}. Must be a 2-letter ISO 639-1 code (e.g., 'en', 'es', 'fr')",
        )

    if language:
        language = language.lower()

    if audio.content_type not in settings.ALLOWED_AUDIO_TYPES:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid file type: {audio.content_type}. Allowed types: {', '.join(settings.ALLOWED_AUDIO_TYPES)}",
        )

    temp_file = None
    temp_path = None

    try:
        content = await audio.read()

        if len(content) > settings.MAX_FILE_SIZE:
            raise HTTPException(
                status_code=400,
                detail=f"File too large. Maximum size: {settings.MAX_FILE_SIZE / (1024 * 1024)}MB",
            )

        filename = audio.filename or "audio.wav"
        safe_filename = re.sub(r"[^a-zA-Z0-9._-]", "_", Path(filename).name)
        file_extension = os.path.splitext(safe_filename)[1] or ".wav"

        allowed_extensions = {".mp3", ".wav", ".flac", ".ogg", ".m4a", ".mp4", ".webm"}
        if file_extension.lower() not in allowed_extensions:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid file extension: {file_extension}. Allowed: {', '.join(allowed_extensions)}",
            )

        temp_file = tempfile.NamedTemporaryFile(delete=False, suffix=file_extension)
        temp_path = temp_file.name

        _ = temp_file.write(content)
        temp_file.close()

        logger.info(
            "Processing file: %s (size: %d bytes)", audio.filename, len(content)
        )

        audio_id = audio_cache.store_audio(temp_path, safe_filename)

        result = transcription_service.transcribe_audio(
            audio_path=temp_path,
            language=language,
            task=task.value,
            initial_prompt=initial_prompt,
            audio_id=audio_id,
        )

        return JSONResponse(content=result.to_dict())

    except HTTPException:
        raise
    except Exception as e:
        logger.error("Transcription error: %s", str(e), exc_info=True)
        raise HTTPException(
            status_code=500, detail=f"Transcription failed: {e!s}"
        ) from e
    finally:
        if temp_path and os.path.exists(temp_path):
            try:
                os.unlink(temp_path)
            except Exception as cleanup_error:
                logger.warning(
                    "Failed to delete temp file %s: %s", temp_path, str(cleanup_error)
                )


@router.get("/health", response_model=None)
async def health_check() -> dict[str, str] | JSONResponse:
    try:
        is_ready = transcription_service.is_initialized
        return {
            "status": "healthy" if is_ready else "initializing",
            "model": settings.WHISPER_MODEL,
            "backend": settings.WHISPER_BACKEND,
        }
    except Exception as e:
        return JSONResponse(
            status_code=503, content={"status": "unhealthy", "error": str(e)}
        )


@router.get("/models")
async def list_models() -> dict[str, list[str] | str]:
    return {
        "models": ["tiny", "base", "small", "medium", "large-v2", "large-v3"],
        "current_model": settings.WHISPER_MODEL,
    }


@router.post("/extract-segment")
async def extract_segment(
    audio_id: str = Form(default=...),  # pyright: ignore[reportCallInDefaultInitializer]
    start: float = Form(default=...),  # pyright: ignore[reportCallInDefaultInitializer]
    end: float = Form(default=...),  # pyright: ignore[reportCallInDefaultInitializer]
) -> FileResponse:
    if start < 0 or end < 0:
        raise HTTPException(
            status_code=400, detail="Start and end times must be non-negative"
        )

    if start >= end:
        raise HTTPException(
            status_code=400, detail="Start time must be before end time"
        )

    try:
        result = audio_cache.extract_segment(audio_id, start, end)

        if result is None:
            raise HTTPException(
                status_code=404,
                detail="Audio file not found or segment extraction failed",
            )

        segment_path, file_ext = result

        return FileResponse(
            path=segment_path,
            media_type="audio/mpeg",
            filename=f"segment_{start:.1f}-{end:.1f}{file_ext}",
            background=None,
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error("Segment extraction error: %s", str(e), exc_info=True)
        raise HTTPException(
            status_code=500, detail=f"Segment extraction failed: {e!s}"
        ) from e
