# AI Transcription Service

I made this project in a weekend after a few conversations with a recruiter at a AIaaS startup, and we had a few conversations about projects that could be interesting being worked on or completed with an internship and it was so intreguing that I decided to give it a try.

## Table of Contents

- [Features](#features)
  - [Core Capabilities](#core-capabilities)
  - [User Interface](#user-interface)
  - [Performance](#performance)
- [Tech Stack](#tech-stack)
  - [Frontend](#frontend)
  - [Backend](#backend)
- [Architecture](#architecture)
- [Future Improvements](#future-improvements)
- [AI Usage](#ai-usage)
- [Configuration](#configuration)
  - [Backend Configuration (.env)](#backend-configuration-env)
  - [Model Selection Guide](#model-selection-guide)
  - [Frontend Configuration](#frontend-configuration)
- [Project Structure](#project-structure)
- [Usage Examples](#usage-examples)
- [License](#license)

## Features
### Core Capabilities
- **Fast Transcription**: 4-5x faster than standard Whisper using CTranslate2 backend
- **Multi-Language Support**: Automatic detection and transcription of 99+ languages
- **Translation**: Built-in translation to English from any supported language
- **Word-Level Timestamps**: Precise timing information for each word
- **Multiple Audio Formats**: MP3, WAV, M4A, FLAC, OGG, WebM, MP4

### User Interface
- **Drag & Drop Upload**: Intuitive file upload with visual feedback
- **Real-Time Progress**: Loading states and error handling
- **Formatted Results**: JSON viewer with copy and download functionality
- **Responsive Design**: Modern gradient UI that works on all devices

### Performance
- **GPU Acceleration**: Automatic CUDA detection for NVIDIA GPUs
- **CPU Optimization**: Efficient CPU fallback with int8 quantization
- **Model Caching**: Single model instance shared across requests
- **Voice Activity Detection**: Automatic speech segmentation for faster processing

## Tech Stack

### Frontend
- **React** 18.2.0 - Modern UI library
- **Vite** 5.0.8 - Lightning-fast build tool
- **Vanilla CSS** - Component-scoped styling

### Backend
- **FastAPI** 0.115.0 - High-performance Python web framework
- **WhisperS2T** 1.3.1 - Optimized Whisper implementation
- **CTranslate2** - Production-ready inference engine
- **Uvicorn** 0.32.1 - ASGI server

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                      User Browser                            │
│                                                              │
│  ┌────────────────────────────────────────────────────┐    │
│  │         React App (Port 3000)                      │    │
│  │  ┌──────────────┐    ┌────────────────────────┐  │    │
│  │  │AudioUploader │    │TranscriptionDisplay   │  │    │
│  │  └──────┬───────┘    └────────────────────────┘  │    │
│  │         │                                          │    │
│  │         └──────────── App.jsx ────────────────────│    │
│  └─────────────────────────┬──────────────────────────┘    │
└────────────────────────────┼─────────────────────────────────┘
                             │
                    ┌────────▼─────────┐
                    │  Vite Proxy      │
                    │  /api → :5000    │
                    └────────┬──────────┘
                             │
┌────────────────────────────▼─────────────────────────────────┐
│                    Backend Server (Port 5000)                │
│                                                              │
│  ┌──────────────────────────────────────────────────────┐  │
│  │                FastAPI Application                   │  │
│  │  ┌─────────────────┐      ┌──────────────────────┐  │  │
│  │  │  API Routes     │◄────►│ TranscriptionService │  │  │
│  │  │  - /transcribe  │      │  (Singleton Pattern) │  │  │
│  │  │  - /health      │      └──────────┬──────────┘  │  │
│  │  │  - /models      │                 │             │  │
│  │  └─────────────────┘                 │             │  │
│  └────────────────────────────────────┬─┼──────────────┘  │
│                                       │ │                  │
│  ┌────────────────────────────────────▼─▼──────────────┐  │
│  │            WhisperS2T + CTranslate2                  │  │
│  │  - Model: tiny/base/small/medium/large-v2/large-v3  │  │
│  │  - Backend: CTranslate2 (GPU/CPU optimized)         │  │
│  │  - VAD: Automatic speech segmentation               │  │
│  └──────────────────────────────────────────────────────┘  │
└──────────────────────────────────────────────────────────────┘
```

**Request Flow:**
1. User uploads audio file via React UI
2. Request proxied through Vite (`/api/*` → `localhost:5000`)
3. FastAPI validates and saves file to temporary storage
4. TranscriptionService processes audio with WhisperS2T
5. JSON response with segments and timestamps returned to frontend
6. React displays formatted results with copy/download options

## Future Improvements
If I were to continue to develop this application I would add a few key features such as.

Authentication and Authorization
- User registration and login
- Role-based access control
- Secure token-based authentication

With logins we can then store all uploaded files on something like a Cloudflare R2 for long term storage, users can look at their history and download previous segments etc.

## AI Usage

For this project I've generally focused on using Claude Sonnet 4.5 for small improvements such as generating pieces of the UI which accelerated me doing quick UI improvements and restyles a lot quicker.

I've also used Sonnet 4.5 for some backend integration but mostly to try and make the architecture as clean as I possibly could since it's my first Python project.

## Configuration

### Backend Configuration (.env)

Key settings in `backend/.env`:

```bash
# Model Selection (accuracy vs speed tradeoff)
WHISPER_MODEL=small              # tiny, base, small, medium, large-v2, large-v3

# Compute Device
COMPUTE_DEVICE=auto              # auto, cpu, cuda

# File Upload Limits
MAX_FILE_SIZE=104857600          # 100MB in bytes

# Performance Tuning
BATCH_SIZE=32                    # Lower if memory issues occur
WORD_TIMESTAMPS=true             # Enable word-level timing

# CORS Origins (add your production domains)
BACKEND_CORS_ORIGINS=["http://localhost:3000", "http://localhost:5173"]
```

### Model Selection Guide

| Model | VRAM | Speed | Accuracy | Best For |
|-------|------|-------|----------|----------|
| `tiny` | ~1GB | ~32x | Low | Development, testing |
| `base` | ~1GB | ~16x | Fair | Quick transcriptions |
| `small` | ~2GB | ~6x | Good | **Recommended for CPU** |
| `medium` | ~5GB | ~2x | Very Good | GPU systems, balanced |
| `large-v2` | ~10GB | 1x | Excellent | Production (stable) |
| `large-v3` | ~10GB | 1x | Best | **Production (latest)** |

**Recommendations:**
- **Development**: Start with `small` for fast iteration
- **CPU-Only**: Use `small` (best balance of speed/accuracy)
- **GPU (NVIDIA)**: Use `large-v3` for best results
- **AMD GPU**: Use CPU mode with `small` model

### Frontend Configuration

Edit `frontend/vite.config.js` to change ports or proxy settings:

```javascript
export default defineConfig({
  server: {
    port: 3000,              // Frontend port
    proxy: {
      '/api': {
        target: 'http://localhost:5000',  // Backend URL
        changeOrigin: true
      }
    }
  }
})
```

## Project Structure

```
ai_transcriptions/
├── frontend/                       # React + Vite frontend
│   ├── src/
│   │   ├── components/
│   │   │   ├── AudioUploader.jsx          # File upload component
│   │   │   ├── AudioUploader.css
│   │   │   ├── TranscriptionDisplay.jsx   # Results display
│   │   │   └── TranscriptionDisplay.css
│   │   ├── App.jsx                        # Main app (state container)
│   │   ├── App.css
│   │   ├── main.jsx                       # Entry point
│   │   └── index.css
│   ├── public/
│   ├── index.html
│   ├── vite.config.js              # Vite configuration
│   ├── package.json
│   └── README.md                   # Frontend documentation
│
├── backend/                        # FastAPI + WhisperS2T backend
│   ├── app/
│   │   ├── main.py                        # FastAPI app, startup/shutdown
│   │   ├── core/
│   │   │   └── config.py                  # Settings (from .env)
│   │   ├── api/
│   │   │   └── routes/
│   │   │       └── transcription.py       # API endpoints
│   │   ├── services/
│   │   │   └── transcription.py           # WhisperS2T service
│   │   ├── models/                        # Pydantic models (future)
│   │   └── utils/                         # Utilities (future)
│   ├── tests/                      # Test suite (future)
│   ├── .env.example                # Environment template
│   ├── requirements.txt            # Python dependencies
│   └── README.md                   # Backend documentation
│
├── CLAUDE.md                       # AI coding assistant instructions
├── README.md                       # This file
└── .gitignore
```

## Usage Examples

1. Start both frontend and backend servers
2. Open http://localhost:3000
3. Drag and drop an audio file or click to browse
4. Click "Transcribe" and wait for results
5. Copy to clipboard or download JSON

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

Copyright (c) 2025 Laurids Pedersen
