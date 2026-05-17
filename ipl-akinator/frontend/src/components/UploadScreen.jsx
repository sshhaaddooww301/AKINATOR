import { useCallback, useState } from 'react'

export default function UploadScreen({ onUpload, loading, error, playerCount, columns }) {
  const [dragOver, setDragOver] = useState(false)
  const [uploaded, setUploaded] = useState(false)

  const handleDrop = useCallback((e) => {
    e.preventDefault()
    setDragOver(false)
    const file = e.dataTransfer.files[0]
    if (file && file.name.endsWith('.csv')) {
      onUpload(file)
      setUploaded(true)
    }
  }, [onUpload])

  const handleChange = useCallback((e) => {
    const file = e.target.files[0]
    if (file && file.name.endsWith('.csv')) {
      onUpload(file)
      setUploaded(true)
    }
  }, [onUpload])

  return (
    <div className="upload-screen">
      <div className="upload-center">
        <h1 className="upload-logo">🏏 IPL AKINATOR</h1>
        <p className="upload-subtitle">AI-Powered Cricket Mind Reader</p>

        {!uploaded ? (
          <div
            className={`upload-zone ${dragOver ? 'drag-active' : ''}`}
            onDragOver={(e) => { e.preventDefault(); setDragOver(true) }}
            onDragLeave={() => setDragOver(false)}
            onDrop={handleDrop}
            onClick={() => document.getElementById('csv-input').click()}
          >
            <div className="upload-icon">📁</div>
            <p className="upload-text">Drop your players CSV here</p>
            <p className="upload-hint">or click to browse</p>
            <input
              id="csv-input"
              type="file"
              accept=".csv"
              style={{ display: 'none' }}
              onChange={handleChange}
            />
          </div>
        ) : (
          <div className="upload-success">
            <div className="upload-check">✅</div>
            <p className="upload-count">{playerCount} players loaded</p>
            <p className="upload-cols">Columns: {columns.join(', ')}</p>
            <button className="btn-primary upload-start-btn" onClick={() => window.location.reload()}>
              START GAME →
            </button>
          </div>
        )}

        {loading && (
          <div className="upload-loading">
            <div className="spinner" />
            <p>Parsing CSV...</p>
          </div>
        )}

        {error && (
          <div className="upload-error">{error}</div>
        )}
      </div>
    </div>
  )
}
