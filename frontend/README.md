# AI Transcription Frontend

React + Vite frontend for the AI Transcription Service. For complete project documentation, see the [main README](../README.md).

The app will be available at **http://localhost:3000**

## Features

- Drag & drop file upload
- Real-time transcription status
- JSON results viewer with copy/download
- Modern gradient UI design

## Tech Stack

- React 18.2.0
- Vite 5.0.8
- Vanilla CSS

## Project Structure

```
frontend/
├── src/
│   ├── components/
│   │   ├── AudioUploader.jsx         # File upload UI
│   │   ├── AudioUploader.css
│   │   ├── TranscriptionDisplay.jsx  # Results display
│   │   └── TranscriptionDisplay.css
│   ├── App.jsx                       # Main component
│   ├── App.css
│   ├── main.jsx
│   └── index.css
├── vite.config.js                    # Vite config with API proxy
└── package.json
```

## Component Architecture

**App.jsx** - Main state container
- Manages transcription state, loading, and errors
- Coordinates between AudioUploader and TranscriptionDisplay

**AudioUploader.jsx** - File upload component
- Drag-and-drop zone
- File validation (type and size)
- Upload button with loading state

**TranscriptionDisplay.jsx** - Results component
- Formatted JSON display
- Copy to clipboard
- Download as JSON file

## Development Notes

- **HMR**: Hot Module Replacement preserves state during development
- **File Limits**: Frontend validates max 100MB file size
- **Supported Formats**: MP3, WAV, M4A, FLAC, OGG, WebM, MP4

## Documentation

For detailed information, see:
- [Main Project README](../README.md) - Full project documentation
- [Backend README](../backend/README.md) - API documentation
- [Vite Documentation](https://vitejs.dev/)
- [React Documentation](https://react.dev/)

## License

MIT License - see [LICENSE](../LICENSE)
