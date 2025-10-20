# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

AI Transcription Service - A full-stack application for audio transcription using WhisperS2T with CTranslate2 backend optimization. Frontend is React + Vite, backend is FastAPI + WhisperS2T.

## Architecture

**Monorepo Structure:**
```
ai_transcriptions/
├── frontend/          # React + Vite (Port 3000)
├── backend/           # FastAPI + WhisperS2T (Port 5000)
```

**Request Flow:**
```
React UI → Vite Proxy (/api) → FastAPI → WhisperS2T (CTranslate2) → JSON Response
```

The frontend proxies `/api/*` requests to `http://localhost:5000` via Vite configuration.

## Common Commands

### Frontend (React + Vite)
```bash
cd frontend
npm install                    # Install dependencies
npm run dev                    # Start dev server on :3000
npm run build                  # Production build
npm run preview                # Preview production build
```

### Backend (FastAPI + WhisperS2T)
```bash
cd backend

# First time setup
python -m venv venv
venv\Scripts\activate          # Windows
# source venv/bin/activate     # Linux/Mac

pip install -r requirements.txt

# Configure environment
copy .env.example .env         # Windows
# cp .env.example .env         # Linux/Mac

# Run server
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 5000

# Or using main.py directly
python app/main.py
```

### System Dependencies (Backend)
```bash
# Ubuntu/Debian
sudo apt-get install -y libsndfile1 ffmpeg

# macOS
brew install ffmpeg

# Windows
scoop install ffmpeg
```

## Key Architecture Patterns

### Backend Service Layer

**TranscriptionService** (`backend/app/services/transcription.py`):
- Singleton pattern - single model instance in memory
- Lazy initialization - model loads on first request (not startup)
- Uses `whisper_s2t.load_model()` with CTranslate2 backend
- Main method: `transcribe_audio(audio_path, language, task, initial_prompt)`
- Returns structured JSON with segments and word-level timestamps

**Model Lifecycle:**
1. App startup: Service created but model NOT loaded
2. First `/api/transcribe` request: `initialize()` loads model into memory
3. Subsequent requests: Reuse cached model
4. App shutdown: `cleanup()` releases model from memory

### API Communication

**Endpoints** (`backend/app/api/routes/transcription.py`):
- `POST /api/transcribe` - Multipart file upload (audio + optional params)
- `GET /api/health` - Service health and model initialization status
- `GET /api/models` - List available Whisper model sizes

**File Upload Flow:**
1. Validate MIME type against `ALLOWED_AUDIO_TYPES`
2. Check file size < `MAX_FILE_SIZE` (default 100MB)
3. Write to temporary file with preserved extension
4. Call transcription service
5. Delete temp file (even on error)

### Frontend State Management

**App.jsx** is the state container:
- `transcription` - Full API response with segments and metadata
- `loading` - Boolean flag for upload/processing state
- `error` - Error message string or null

**Component Responsibilities:**
- `AudioUploader.jsx` - File selection UI, drag-drop, validation, upload trigger
- `TranscriptionDisplay.jsx` - JSON display, copy to clipboard, download file

### Configuration Management

**Backend** (`backend/app/core/config.py`):
- Pydantic BaseSettings with `.env` file support
- Key settings:
  - `WHISPER_MODEL` - Model size (tiny/base/small/medium/large-v2/large-v3)
  - `WHISPER_BACKEND` - Always "CTranslate2" for optimization
  - `BATCH_SIZE` - Default 32 for batch processing
  - `WORD_TIMESTAMPS` - Enables word-level timing (default true)
  - `MAX_FILE_SIZE` - File upload limit in bytes (100MB)

**Model Size Selection:**
| Model | VRAM | Speed | Use Case |
|-------|------|-------|----------|
| tiny/base | ~1GB | Fast | Development/testing |
| small | ~2GB | Good | CPU-only systems |
| medium | ~5GB | Moderate | Balanced accuracy/speed |
| large-v2/v3 | ~10GB | Slow | Production with GPU |

## Important Implementation Details

### WhisperS2T with CTranslate2

**Why CTranslate2:**
- 4-5x faster inference than standard PyTorch
- Automatic GPU acceleration (CUDA) with CPU fallback
- Lower memory footprint
- Built-in batch processing

**Transcription Pipeline:**
1. `model.transcribe_with_vad()` - Uses Voice Activity Detection for auto-segmentation
2. Returns list of segments with text, start/end times, and word details
3. Service formats into structured JSON with metadata

**Output Structure:**
```json
{
  "text": "Combined transcript",
  "segments": [
    {
      "id": 0,
      "text": "Segment text",
      "start": 0.0,
      "end": 2.5,
      "words": [
        {"word": "Hello", "start": 0.0, "end": 0.5, "probability": 0.99}
      ]
    }
  ],
  "language": "en",
  "task": "transcribe",
  "duration": 120.5,
  "file": "audio.mp3"
}
```

### CORS Configuration

Backend allows requests from:
- `http://localhost:3000` (Vite dev server)
- `http://localhost:5173` (Alternative Vite port)

Configured in `backend/app/main.py` via `CORSMiddleware`.

### File Handling

**Temp File Management:**
- Audio files written to OS temp directory with `tempfile.NamedTemporaryFile(delete=False)`
- Original file extension preserved (required by audio libraries)
- Cleanup in `finally` block ensures deletion even on errors

**Supported Formats:**
MP3, WAV, FLAC, OGG, M4A, MP4, WebM - defined in `ALLOWED_AUDIO_TYPES`

## Development Workflow

### Adding New Model Options

1. Update `WHISPER_MODEL` in `.env`
2. Model auto-downloads on first use
3. Check `backend/README.md` for model requirements (VRAM/speed)

### Frontend Component Changes

Components are self-contained with co-located CSS:
- `AudioUploader.jsx` + `AudioUploader.css`
- `TranscriptionDisplay.jsx` + `TranscriptionDisplay.css`

Styling uses purple gradient theme (`#667eea` to `#764ba2`).

### Backend Endpoint Changes

1. Add route in `backend/app/api/routes/transcription.py`
2. Include router in `backend/app/main.py` if new file
3. API docs auto-generate at `http://localhost:5000/docs`

## Troubleshooting Notes

### Model Not Loading
- First transcription is slower (model download + VAD JIT compilation)
- Check logs for initialization errors
- Verify FFmpeg is installed and in PATH

### Memory Issues
- Reduce `WHISPER_MODEL` to smaller size
- Decrease `BATCH_SIZE` in `.env`
- Close other memory-intensive applications

### CORS Errors
- Ensure backend is running on port 5000
- Check `BACKEND_CORS_ORIGINS` includes frontend origin
- Verify Vite proxy config in `frontend/vite.config.js`

### File Upload Failures
- Check file size < `MAX_FILE_SIZE`
- Verify MIME type in `ALLOWED_AUDIO_TYPES`
- Ensure temp directory is writable

## API Testing

```bash
# Health check
curl http://localhost:5000/api/health

# List models
curl http://localhost:5000/api/models

# Transcribe audio
curl -X POST http://localhost:5000/api/transcribe \
  -F "audio=@path/to/audio.mp3" \
  -F "language=en" \
  -F "task=transcribe"
```

## Performance Notes

- **GPU Acceleration:** CTranslate2 auto-detects and uses CUDA if available
- **Batch Processing:** Adjust `BATCH_SIZE` based on available memory
- **VAD Optimization:** Automatically skips silence for faster processing
- **Model Caching:** Model stays in memory between requests (no reload)
