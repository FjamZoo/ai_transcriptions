from __future__ import annotations

import logging
import os
from typing import Any

import whisper_s2t  # pyright: ignore[reportMissingTypeStubs]

from ..core.config import settings
from ..models import Segment, Transcription, Word

logger = logging.getLogger(__name__)


class TranscriptionService:
    def __init__(self) -> None:
        self.model: Any | None = None  # pyright: ignore[reportExplicitAny]
        self.is_initialized: bool = False

    def initialize(self) -> None:
        if self.is_initialized:
            return

        try:
            device_info = self._get_device_info()
            logger.info("Device detection: %s", device_info)

            logger.info(
                "Loading Whisper model: %s with %s backend",
                settings.WHISPER_MODEL,
                settings.WHISPER_BACKEND,
            )

            asr_options: dict[str, Any] = {}  # pyright: ignore[reportExplicitAny]
            if settings.WORD_TIMESTAMPS:
                asr_options["word_timestamps"] = True

            compute_type: str = "default"
            device: str = settings.COMPUTE_DEVICE.lower()

            if device == "cpu":
                compute_type = "int8"
                logger.info("Using CPU with int8 quantization for better performance")

            self.model = whisper_s2t.load_model(  # pyright: ignore[reportUnknownMemberType]
                model_identifier=settings.WHISPER_MODEL,
                backend=settings.WHISPER_BACKEND,
                asr_options=asr_options,
                device=device,
                compute_type=compute_type,
            )

            self.is_initialized = True
            logger.info("Whisper model loaded successfully")

        except Exception as e:
            logger.error("Failed to load Whisper model: %s", str(e))
            raise

    def _get_device_info(self) -> str:
        try:
            import torch

            if torch.cuda.is_available():
                gpu_name = torch.cuda.get_device_name(0)
                return f"CUDA available (GPU: {gpu_name})"
            return "CUDA not available - using CPU"
        except ImportError:
            return "CPU mode (PyTorch not available)"
        except Exception as e:
            return f"CPU mode (device detection error: {e!s})"

    def transcribe_audio(
        self,
        audio_path: str,
        language: str | None = None,
        task: str | None = None,
        initial_prompt: str | None = None,
        audio_id: str | None = None,
    ) -> Transcription:
        if not self.is_initialized:
            self.initialize()

        language = language or settings.DEFAULT_LANGUAGE
        task = task or settings.DEFAULT_TASK

        try:
            logger.info("Transcribing audio file: %s", audio_path)

            files: list[str] = [audio_path]
            lang_codes: list[str] = [language]
            tasks: list[str] = [task]
            initial_prompts: list[str | None] = [initial_prompt]

            if self.model is None:
                raise RuntimeError("Model not initialized")

            output: Any = self.model.transcribe_with_vad(  # type: ignore[misc]  # pyright: ignore[reportAny, reportExplicitAny]
                files,
                lang_codes=lang_codes,
                tasks=tasks,
                initial_prompts=initial_prompts,
                batch_size=settings.BATCH_SIZE,
            )

            segments: Any = output[0]  # pyright: ignore[reportAny, reportExplicitAny]
            result = self._format_output(segments, audio_path, language, task, audio_id)  # pyright: ignore[reportAny]

            logger.info("Transcription completed for: %s", audio_path)
            return result

        except Exception as e:
            logger.error("Transcription failed for %s: %s", audio_path, str(e))
            raise

    def _format_output(
        self,
        segments: list[dict[str, Any]],  # pyright: ignore[reportExplicitAny]
        audio_path: str,
        language: str,
        task: str,
        audio_id: str | None = None,
    ) -> Transcription:
        full_text = " ".join(seg.get("text", "").strip() for seg in segments)  # pyright: ignore[reportAny]

        formatted_segments: list[Segment] = []
        for i, seg in enumerate(segments):
            words: list[Word] | None = None
            if "words" in seg and seg["words"]:
                words = [
                    Word(
                        word=word.get("word", ""),  # pyright: ignore[reportAny]
                        start=word.get("start", 0.0),  # pyright: ignore[reportAny]
                        end=word.get("end", 0.0),  # pyright: ignore[reportAny]
                        probability=word.get("probability", 0.0),  # pyright: ignore[reportAny]
                    )
                    for word in seg["words"]  # pyright: ignore[reportAny]
                ]

            segment = Segment(
                id=i,
                text=seg.get("text", "").strip(),  # pyright: ignore[reportAny]
                start=seg.get("start_time", 0.0),  # pyright: ignore[reportAny]
                end=seg.get("end_time", 0.0),  # pyright: ignore[reportAny]
                words=words,
            )
            formatted_segments.append(segment)

        return Transcription(
            text=full_text,
            segments=formatted_segments,
            language=language,
            task=task,
            duration=segments[-1].get("end_time", 0.0) if segments else 0.0,
            file=os.path.basename(audio_path),
            audio_id=audio_id,
        )

    def cleanup(self) -> None:
        if self.model is not None:
            del self.model
            self.model = None
            self.is_initialized = False
            logger.info("Transcription service cleaned up successfully")


transcription_service = TranscriptionService()
