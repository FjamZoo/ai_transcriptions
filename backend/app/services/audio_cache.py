from __future__ import annotations

import logging
import os
import shutil
import tempfile
import uuid
from pathlib import Path
from typing import Any

logger = logging.getLogger(__name__)


class AudioCache:
    def __init__(self) -> None:
        self.cache_dir = Path(tempfile.gettempdir()) / "transcription_audio_cache"
        self.cache_dir.mkdir(exist_ok=True)
        logger.info("Audio cache directory: %s", self.cache_dir)

    def store_audio(self, source_path: str, original_filename: str) -> str:
        audio_id = str(uuid.uuid4())
        file_extension = os.path.splitext(original_filename)[1] or ".wav"
        cached_path = self.cache_dir / f"{audio_id}{file_extension}"

        shutil.copy2(source_path, cached_path)
        logger.info("Cached audio file: %s -> %s", original_filename, audio_id)

        return audio_id

    def get_audio_path(self, audio_id: str) -> str | None:
        for file in self.cache_dir.glob(f"{audio_id}.*"):
            if file.is_file():
                return str(file)
        return None

    def extract_segment(
        self, audio_id: str, start: float, end: float
    ) -> tuple[str, str] | None:
        source_path = self.get_audio_path(audio_id)
        if not source_path:
            logger.error("Audio file not found for ID: %s", audio_id)
            return None

        try:
            import subprocess

            source_ext = os.path.splitext(source_path)[1]
            output_file = tempfile.NamedTemporaryFile(
                delete=False, suffix=source_ext, dir=self.cache_dir
            )
            output_path = output_file.name
            output_file.close()

            duration = end - start

            result = subprocess.run(
                [
                    "ffmpeg",
                    "-i",
                    source_path,
                    "-ss",
                    str(start),
                    "-t",
                    str(duration),
                    "-c",
                    "copy",
                    "-y",
                    output_path,
                ],
                capture_output=True,
                text=True,
                check=True,
            )

            logger.info(
                "Extracted segment from %s: %.2f-%.2f seconds", audio_id, start, end
            )
            return output_path, source_ext

        except subprocess.CalledProcessError as e:
            logger.error("FFmpeg extraction failed: %s", e.stderr)
            if os.path.exists(output_path):
                os.unlink(output_path)
            return None
        except Exception as e:
            logger.error("Segment extraction error: %s", str(e))
            return None

    def cleanup_old_files(self, max_age_hours: int = 24) -> None:
        import time

        current_time = time.time()
        max_age_seconds = max_age_hours * 3600

        for file in self.cache_dir.glob("*"):
            if file.is_file():
                file_age = current_time - file.stat().st_mtime
                if file_age > max_age_seconds:
                    try:
                        file.unlink()
                        logger.info("Cleaned up old cache file: %s", file.name)
                    except Exception as e:
                        logger.warning(
                            "Failed to delete old file %s: %s", file.name, str(e)
                        )


audio_cache = AudioCache()
