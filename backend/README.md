# AI Transcription Backend

Backend service for audio transcription using WhisperS2T with CTranslate2 backend.

## Features

- Fast audio transcription using Whisper model with CTranslate2 optimization
- Support for multiple audio formats (MP3, WAV, M4A, FLAC, OGG, etc.)
- Word-level timestamps
- Automatic language detection
- Translation to English
- RESTful API with FastAPI
- Automatic speech segmentation with VAD (Voice Activity Detection)

## Prerequisites

### System Dependencies

**Ubuntu/Debian:**
```bash
sudo apt-get update
sudo apt-get install -y libsndfile1 ffmpeg
```

**macOS:**
```bash
brew install ffmpeg
```

**Windows:**
```bash
scoop install ffmpeg
```

## Installation

1. Create a virtual environment:
```bash
python -m venv venv

# On Windows
venv\Scripts\activate

# On Linux/Mac
source venv/bin/activate
```

2. Install Python dependencies:
```bash
pip install -r requirements.txt
```

3. Create environment configuration:
```bash
cp .env.example .env
```

Edit `.env` to configure your settings (especially the model size).

## Model Selection

WhisperS2T supports the following models:

| Model | Parameters | English-only | Multilingual | Required VRAM | Speed |
|-------|-----------|--------------|--------------|---------------|--------|
| tiny | 39M | tiny.en | tiny | ~1 GB | ~32x |
| base | 74M | base.en | base | ~1 GB | ~16x |
| small | 244M | small.en | small | ~2 GB | ~6x |
| medium | 769M | medium.en | medium | ~5 GB | ~2x |
| large-v2 | 1550M | N/A | large-v2 | ~10 GB | 1x |
| large-v3 | 1550M | N/A | large-v3 | ~10 GB | 1x |

**Recommendation:**
- For development/testing: `small` or `medium`
- For production with GPU: `large-v2` or `large-v3`
- For CPU-only systems: `small` or `base`

## Running the Server

### Development Mode
```bash
cd backend
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 5000
```

### Production Mode
```bash
cd backend
python app/main.py
```

The API will be available at:
- API: http://localhost:5000
- API Docs: http://localhost:5000/docs
- Health Check: http://localhost:5000/health

## API Endpoints

### POST /api/transcribe

Transcribe an audio file.

**Request:**
- Method: `POST`
- Content-Type: `multipart/form-data`
- Body:
  - `audio` (file, required): Audio file to transcribe
  - `language` (string, optional): Language code (e.g., 'en', 'es', 'fr')
  - `task` (string, optional): 'transcribe' or 'translate' (default: 'transcribe')
  - `initial_prompt` (string, optional): Text to guide transcription

**Response:**
```json
{
  "text": "Full transcription text",
  "segments": [
    {
      "id": 0,
      "text": "Segment text",
      "start": 0.0,
      "end": 2.5,
      "words": [
        {
          "word": "Hello",
          "start": 0.0,
          "end": 0.5,
          "probability": 0.99
        }
      ]
    }
  ],
  "language": "en",
  "task": "transcribe",
  "duration": 120.5,
  "file": "audio.mp3"
}
```

### GET /api/health

Check service health and initialization status.

### GET /api/models

List available Whisper models.

## Testing with cURL

```bash
curl -X POST "http://localhost:5000/api/transcribe" \
  -F "audio=@/path/to/audio.mp3" \
  -F "language=en" \
  -F "task=transcribe"
```

## Performance Notes

1. **First Run**: The first transcription may be slower due to model loading and VAD JIT compilation
2. **GPU Acceleration**: CTranslate2 automatically uses GPU if available (CUDA-enabled GPU)
3. **Memory Requirements**: Ensure sufficient RAM/VRAM based on model size
4. **Batch Processing**: Adjust `BATCH_SIZE` in `.env` based on available memory

## Troubleshooting

### Model Download Issues
Models are automatically downloaded on first use. If download fails:
```bash
# Manually download using whisper_s2t
python -c "import whisper_s2t; whisper_s2t.load_model('large-v2', backend='CTranslate2')"
```

### FFmpeg Not Found
Ensure FFmpeg is installed and in PATH:
```bash
ffmpeg -version
```

### CUDA/GPU Issues
To use GPU acceleration, ensure you have:
- CUDA-compatible GPU
- CUDA toolkit installed
- Correct PyTorch version with CUDA support

### Memory Errors
If you encounter OOM errors:
1. Use a smaller model (e.g., `small` instead of `large-v2`)
2. Reduce `BATCH_SIZE` in `.env`
3. Process shorter audio files

## Development

### Project Structure
```
backend/
├── app/
│   ├── __init__.py
│   ├── main.py                 # FastAPI application
│   ├── core/
│   │   ├── __init__.py
│   │   └── config.py          # Configuration settings
│   ├── api/
│   │   ├── __init__.py
│   │   └── routes/
│   │       ├── __init__.py
│   │       └── transcription.py  # API endpoints
│   ├── services/
│   │   ├── __init__.py
│   │   └── transcription.py    # WhisperS2T service
│   ├── models/
│   │   └── __init__.py
│   └── utils/
│       └── __init__.py
├── tests/
│   └── __init__.py
├── requirements.txt
├── .env.example
└── README.md
```

## License

See main project LICENSE file.
