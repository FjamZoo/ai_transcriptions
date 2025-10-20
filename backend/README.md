# AI Transcription Backend

FastAPI backendFastAPI backend service for audio transcription using WhisperS2T with CTranslate2. optimization. Provides fast, accurate speech-to-text transcription with word-level timestamps and automatic language detectionFor complete project documentation, see the [main README](../README.md).

## Quick Start

- **Fast Transcription**: WhisperS2T with CTranslate2 backend (4-5x faster than standard PyTorch)
- **Multiple Audio Formats**: MP3, WAV, M4A, FLAC, OGG, WebM, MP4
- **Word-Level Timestamps**: Precise timing for each word
- **Automatic Language Detection**: Supports 99+ languages
- **Translation to English**: Built-in translation capability
- **Voice Activity Detection (VAD)**: Automatic speech segmentation
- **RESTful API**: FastAPI with automatic OpenAPI documentation
- **GPU Acceleration**: Automatic CUDA detection with CPU fallback
- **Singleton Model Service**: Efficient memory usage with model caching

## Tech Stack

- **FastAPI** 0.115.0 - Modern web framework
- **WhisperS2T** 1.3.1 - Optimized Whisper implementation
- **CTranslate2** - High-performance inference engine
- **Uvicorn** 0.32.1 - ASGI server
- **Pydantic** 2.10.6 - Data validation
- **Python-multipart** 0.0.20 - File upload handling

The API will be available at **http://localhost:5000**

## System Requirements

**FFmpeg** is required for audio processing:

```bash
# Ubuntu/Debian
sudo apt-get install -y ffmpeg libsndfile1

# macOS
brew install ffmpeg

# Windows
scoop install ffmpeg
```

##### UsingTech UvicornStack

- DirectlyFastAPI (Production)0.115.0WhisperS2T1.3.1 (with CTranslate2)Uvicorn0.32.1Pydantic2.10.6

```bash
uvicorn app.main:app --host 0.0.0.0 --port 5000 --workers 4
```

**Server URLs:**
- API Base: `http://localhost:5000`
- Interactive Docs: `http://localhost:5000/docs`
- Alternative Docs: `http://localhost:5000/redoc`
- Health Check: `http://localhost:5000/api/health`

## API Reference

**POST /api/transcribe**
Upload and transcribe audio file
```bash
curl -X POST http://localhost:5000/api/transcribe \
  -F "audio=@audio.mp3" \
  -F "language=en" \
  -F "task=transcribe"
```

###**GET /api/health**
Check service status
```bash
curlcurlhttp://localhost:5000/api/health
```

**GET Health/api/models**ListavailableWhispermodels
```bash
curlcurl http://localhost:5000/api/healthhttp://localhost:5000/api/models
```

##Interactive ArchitectureAPIdocs **http://localhost:5000/docs**

## ServiceConfiguration

**TranscriptionService**Key (`app/services/transcription.py`):
- **Singleton Pattern**: Single model instance shared across requests
- **Lazy Initialization**: Model loads on first request, not at startup
- **Model Caching**: Keeps model in memory between requests
- **Automatic Cleanup**: Releases resources on shutdownsettings in `.env`:

**Model Lifecycle:**
1. App startup → Service created, model NOT loaded
2. First `/api/transcribe` request → `initialize()` loads model into memory
3. Subsequent requests → Reuse cached model (fast)
4. App shutdown → `cleanup()` releases model from memory

### File Handling

**Upload Flow:**
1. Validate MIME type against `ALLOWED_AUDIO_TYPES`
2. Check file size < `MAX_FILE_SIZE` (default 100MB)
3. Write to temporary file with preserved extension
4. Call transcription service
5. Delete temp file in `finally` block (guaranteed cleanup)

**Supported Formats:**
MP3, WAV, FLAC, OGG, M4A, MP4, WebM

## Project Structure

```bash
# Model Selection
WHISPER_MODEL=small              # tiny, base, small, medium, large-v2, large-v3

# Compute Device
COMPUTE_DEVICE=auto              # auto, cpu, cuda

# File Upload
MAX_FILE_SIZE=104857600          # 100MB

# Performance
BATCH_SIZE=32
WORD_TIMESTAMPS=true
```

### Model Selection

| Model | VRAM | Speed | Best For |
|-------|------|-------|----------|
| tiny | ~1GB | ~32x | Testing |
| base | ~1GB | ~16x | Quick transcriptions |
| small | ~2GB | ~6x | **CPU systems (recommended)** |
| medium | ~5GB | ~2x | GPU, balanced |
| large-v2 | ~10GB | 1x | Production (stable) |
| large-v3 | ~10GB | 1x | **Production (best accuracy)** |

## Project Structure

```
backend/
├── app/
│   ├── main.py                                            # FastAPI app, startup/shutdownapp
│   ├── core/
│   │   └── config.py                                # PydanticSettings from .env from .env
│   ├── api/
│   │   └── routes/
│   │       └── transcription.py     # API endpoints
│   └── services/
│       └── transcription.py         # WhisperS2T service
├── .env.example                     # Environment template
└── requirements.txt                 # Python dependencies
├── requirements.txt
```

## Documentation

For detailed information, see:
- [Main Project README](../README.md) - Complete documentation
- [Frontend README](../frontend/README.md) - UI documentation
- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [WhisperS2T Documentation](https://github.com/shashikg/WhisperS2T)

## License

MIT License - see [LICENSE](../LICENSE)
