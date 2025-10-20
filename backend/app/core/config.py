from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    API_V1_STR: str = "/api"
    PROJECT_NAME: str = "AI Transcription Service"

    BACKEND_CORS_ORIGINS: list[str] = ["http://localhost:3000", "http://localhost:5173"]

    WHISPER_MODEL: str = "large-v2"
    WHISPER_BACKEND: str = "CTranslate2"
    COMPUTE_DEVICE: str = "cpu"

    MAX_FILE_SIZE: int = 100 * 1024 * 1024
    ALLOWED_AUDIO_TYPES: list[str] = [
        "audio/mpeg",
        "audio/mp3",
        "audio/wav",
        "audio/wave",
        "audio/x-wav",
        "audio/flac",
        "audio/ogg",
        "audio/m4a",
        "audio/x-m4a",
        "audio/mp4",
        "audio/webm",
    ]
    UPLOAD_DIR: str = "uploads"

    DEFAULT_LANGUAGE: str = "en"
    DEFAULT_TASK: str = "transcribe"
    BATCH_SIZE: int = 32
    WORD_TIMESTAMPS: bool = True

    class Config:
        env_file: str = ".env"
        case_sensitive: bool = True


settings = Settings()
