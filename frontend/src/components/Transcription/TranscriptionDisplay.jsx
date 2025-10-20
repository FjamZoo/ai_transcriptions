import { useState } from 'react'
import './TranscriptionDisplay.css'

function TranscriptionDisplay({ transcription }) {
  const [copied, setCopied] = useState(false)
  const [copiedSegment, setCopiedSegment] = useState(null)
  const [activeTab, setActiveTab] = useState('text')

  const downloadJSON = () => {
    const dataStr = JSON.stringify(transcription, null, 2)
    const dataBlob = new Blob([dataStr], { type: 'application/json' })
    const url = URL.createObjectURL(dataBlob)
    const link = document.createElement('a')
    link.href = url
    link.download = `transcription-${Date.now()}.json`
    document.body.appendChild(link)
    link.click()
    document.body.removeChild(link)
    URL.revokeObjectURL(url)
  }

  const copyToClipboard = async () => {
    const dataToCopy = activeTab === 'text'
      ? transcription.text
      : JSON.stringify(transcription, null, 2)

    try {
      await navigator.clipboard.writeText(dataToCopy)
      setCopied(true)
      setTimeout(() => setCopied(false), 2000)
    } catch (err) {
      console.error('Failed to copy:', err)
    }
  }

  const copySegment = async (segmentId, text) => {
    try {
      await navigator.clipboard.writeText(text)
      setCopiedSegment(segmentId)
      setTimeout(() => setCopiedSegment(null), 2000)
    } catch (err) {
      console.error('Failed to copy segment:', err)
    }
  }

  const copyPlainText = async () => {
    try {
      await navigator.clipboard.writeText(transcription.text)
      setCopied(true)
      setTimeout(() => setCopied(false), 2000)
    } catch (err) {
      console.error('Failed to copy plain text:', err)
    }
  }

  const downloadSegment = async (segment) => {
    if (!transcription.audio_id) {
      alert('Audio ID not available. Cannot download segment.')
      return
    }

    try {
      const formData = new FormData()
      formData.append('audio_id', transcription.audio_id)
      formData.append('start', segment.start)
      formData.append('end', segment.end)

      const response = await fetch('/api/extract-segment', {
        method: 'POST',
        body: formData,
      })

      if (!response.ok) {
        throw new Error('Failed to extract segment')
      }

      const blob = await response.blob()
      const url = URL.createObjectURL(blob)
      const link = document.createElement('a')
      link.href = url
      link.download = `segment-${segment.id + 1}-${Date.now()}.mp3`
      document.body.appendChild(link)
      link.click()
      document.body.removeChild(link)
      URL.revokeObjectURL(url)
    } catch (err) {
      console.error('Failed to download segment:', err)
      alert('Failed to download segment. The original audio file may no longer be available.')
    }
  }

  const formatDuration = (seconds) => {
    if (!seconds) return '0:00'
    const mins = Math.floor(seconds / 60)
    const secs = Math.floor(seconds % 60)
    return `${mins}:${secs.toString().padStart(2, '0')}`
  }

  const formatTimestamp = (seconds) => {
    if (seconds === undefined || seconds === null) return '0:00.0'

    const hours = Math.floor(seconds / 3600)
    const mins = Math.floor((seconds % 3600) / 60)
    const secs = (seconds % 60).toFixed(1)

    if (hours > 0) {
      return `${hours}:${mins.toString().padStart(2, '0')}:${secs.padStart(4, '0')}`
    }
    return `${mins}:${secs.padStart(4, '0')}`
  }

  return (
    <div className="transcription-display">
      <div className="display-header">
        <div className="header-title">
          <div className="title-icon">
            <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
            </svg>
          </div>
          <div>
            <h2>Transcription Complete</h2>
            {transcription.duration && (
              <p className="header-meta">
                Duration: {formatDuration(transcription.duration)} •
                Language: {transcription.language?.toUpperCase() || 'Unknown'} •
                Segments: {transcription.segments?.length || 0}
              </p>
            )}
          </div>
        </div>

        <div className="header-actions">
          <button
            className="action-button copy-button"
            onClick={copyToClipboard}
            title="Copy to clipboard"
          >
            {copied ? (
              <>
                <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" />
                </svg>
                <span>Copied!</span>
              </>
            ) : (
              <>
                <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M8 16H6a2 2 0 01-2-2V6a2 2 0 012-2h8a2 2 0 012 2v2m-6 12h8a2 2 0 002-2v-8a2 2 0 00-2-2h-8a2 2 0 00-2 2v8a2 2 0 002 2z" />
                </svg>
                <span>Copy</span>
              </>
            )}
          </button>
          <button
            className="action-button download-button"
            onClick={downloadJSON}
            title="Download JSON"
          >
            <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 16v1a3 3 0 003 3h10a3 3 0 003-3v-1m-4-4l-4 4m0 0l-4-4m4 4V4" />
            </svg>
            <span>Download</span>
          </button>
        </div>
      </div>

      <div className="tab-container">
        <div className="tabs">
          <button
            className={`tab ${activeTab === 'text' ? 'active' : ''}`}
            onClick={() => setActiveTab('text')}
          >
            <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 6h16M4 12h16M4 18h7" />
            </svg>
            Text
          </button>
          <button
            className={`tab ${activeTab === 'json' ? 'active' : ''}`}
            onClick={() => setActiveTab('json')}
          >
            <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M10 20l4-16m4 4l4 4-4 4M6 16l-4-4 4-4" />
            </svg>
            JSON
          </button>
        </div>

        <div className="tab-content">
          {activeTab === 'text' && (
            <div className="text-view">
              {transcription.segments && transcription.segments.length > 0 ? (
                transcription.segments.map((segment) => (
                  <div key={segment.id} className="text-segment">
                    <div className="text-segment-header">
                      <span className="text-segment-time">
                        {formatTimestamp(segment.start)} → {formatTimestamp(segment.end)}
                      </span>
                      <div className="segment-actions">
                        <button
                          className="copy-segment-button"
                          onClick={() => copySegment(segment.id, segment.text)}
                          title="Copy segment"
                        >
                          {copiedSegment === segment.id ? (
                            <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" />
                            </svg>
                          ) : (
                            <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M8 16H6a2 2 0 01-2-2V6a2 2 0 012-2h8a2 2 0 012 2v2m-6 12h8a2 2 0 002-2v-8a2 2 0 00-2-2h-8a2 2 0 00-2 2v8a2 2 0 002 2z" />
                            </svg>
                          )}
                        </button>
                        <button
                          className="download-segment-button"
                          onClick={() => downloadSegment(segment)}
                          title="Download segment audio"
                        >
                          <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 16v1a3 3 0 003 3h10a3 3 0 003-3v-1m-4-4l-4 4m0 0l-4-4m4 4V4" />
                          </svg>
                        </button>
                      </div>
                    </div>
                    <p className="text-segment-content">{segment.text}</p>
                  </div>
                ))
              ) : (
                <div className="text-content">
                  {transcription.text || 'No text available'}
                </div>
              )}
            </div>
          )}

          {activeTab === 'json' && (
            <div className="json-view">
              <pre className="json-content">
                {JSON.stringify(transcription, null, 2)}
              </pre>
            </div>
          )}
        </div>
      </div>
    </div>
  )
}

export default TranscriptionDisplay
