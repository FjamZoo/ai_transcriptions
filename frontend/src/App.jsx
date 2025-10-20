import { useState } from 'react'
import { ThemeProvider } from './contexts/ThemeContext'
import AudioUploader from './components/Transcription/AudioUploader'
import TranscriptionDisplay from './components/Transcription/TranscriptionDisplay'
import ThemeToggle from './components/ThemeToggle/ThemeToggle'
import './App.css'

function AppContent() {
  const [transcription, setTranscription] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)
  const [language, setLanguage] = useState('auto')

  const handleFileUpload = async (file) => {
    setLoading(true)
    setError(null)
    setTranscription(null)

    try {
      const formData = new FormData()
      formData.append('audio', file)

      // We should only add language if it's not auto-detect so we can just do a nullable check on the backend
      if (language !== 'auto') {
        formData.append('language', language)
      }

      const response = await fetch('/api/transcribe', {
        method: 'POST',
        body: formData,
      })

      if (!response.ok) {
        const errorData = await response.json().catch(() => ({}))
        throw new Error(errorData.detail || 'Transcription failed')
      }

      const data = await response.json()
      setTranscription(data)
    } catch (err) {
      setError(err.message || 'An error occurred during transcription')
      console.error('Transcription error:', err)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="app">
      <ThemeToggle />

      <div className="app-container">
        <header className="app-header">
          <div className="header-content">
            <div className="logo">
              <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 11a7 7 0 01-7 7m0 0a7 7 0 01-7-7m7 7v4m0 0H8m4 0h4m-4-8a3 3 0 01-3-3V5a3 3 0 116 0v6a3 3 0 01-3 3z" />
              </svg>
            </div>
            <h1>Transcriber</h1>
            <p className="subtitle">Transform audio into accurate, timestamped transcriptions</p>
          </div>
        </header>

        <main className="app-main">
          <AudioUploader
            onFileUpload={handleFileUpload}
            loading={loading}
            language={language}
            onLanguageChange={setLanguage}
          />

          {error && (
            <div className="error-card">
              <div className="error-icon">
                <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 8v4m0 4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
                </svg>
              </div>
              <div className="error-content">
                <h3>Transcription Failed</h3>
                <p>{error}</p>
              </div>
            </div>
          )}

          {transcription && (
            <TranscriptionDisplay transcription={transcription} />
          )}
        </main>

      </div>
    </div>
  )
}

function App() {
  return (
    <ThemeProvider>
      <AppContent />
    </ThemeProvider>
  )
}

export default App
