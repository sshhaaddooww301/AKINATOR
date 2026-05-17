import { useEffect, useState } from 'react'

export default function ResultScreen({ result, history, onPlayAgain }) {
  const [phase, setPhase] = useState(0)

  useEffect(() => {
    const t1 = setTimeout(() => setPhase(1), 200)
    const t2 = setTimeout(() => setPhase(2), 500)
    const t3 = setTimeout(() => setPhase(3), 800)
    const t4 = setTimeout(() => setPhase(4), 1200)
    const t5 = setTimeout(() => setPhase(5), 1500)
    return () => {
      clearTimeout(t1); clearTimeout(t2); clearTimeout(t3); clearTimeout(t4); clearTimeout(t5)
    }
  }, [])

  const badgeColors = {
    'Yes': '#00c864',
    'No': '#ef4444',
    'Maybe': '#f5a623',
    "Don't Know": '#6b7280'
  }

  const row = result?.row || {}
  const entries = Object.entries(row).filter(([k]) => k !== 'name' && k !== 'image_url')

  return (
    <div className="result-screen">
      <div className={`result-card ${phase >= 1 ? 'phase-in' : 'phase-out'}`}>
        <div className="result-image-wrap">
          {phase >= 2 && (
            <>
              {result?.image_url ? (
                <img
                  src={result.image_url}
                  alt={result.confirmed_name}
                  className="result-img"
                  onError={(e) => { e.target.style.display = 'none' }}
                />
              ) : (
                <div className="result-initials">
                  {result?.initials || '?'}
                </div>
              )}
              <div className="pulse-ring" />
            </>
          )}
        </div>

        <h2 className="result-name">{result?.confirmed_name || 'Unknown'}</h2>

        {phase >= 3 && (
          <div className="result-stats-table">
            {entries.map(([key, val]) => (
              <div className="result-stat-row" key={key}>
                <span className="result-stat-label">
                  {key.replace(/_/g, ' ').replace(/\w/g, l => l.toUpperCase())}
                </span>
                <span className="result-stat-value">{String(val)}</span>
              </div>
            ))}
          </div>
        )}

        {phase >= 3 && (
          <div className="result-confidence">
            <span className="result-conf-label">AI Confidence</span>
            <div className="result-conf-bar-wrap">
              <div
                className="result-conf-bar"
                style={{ width: `${result?.confidence || 0}%` }}
              />
              <span className="result-conf-pct">{result?.confidence || 0}%</span>
            </div>
          </div>
        )}

        {phase >= 3 && result?.fun_fact && (
          <div className="result-fun-fact">
            <h4>💡 Fun Fact</h4>
            <p>{result.fun_fact}</p>
          </div>
        )}

        {phase >= 4 && history.length > 0 && (
          <div className="result-history">
            <h4>Q&A History</h4>
            <div className="history-list">
              {history.map((h, i) => (
                <div className="history-item" key={i}>
                  <span className="history-q">Q{i + 1}. {h.q}</span>
                  <span
                    className="history-badge"
                    style={{ background: badgeColors[h.a] || '#6b7280' }}
                  >
                    {h.a}
                  </span>
                </div>
              ))}
            </div>
          </div>
        )}

        {phase >= 5 && (
          <div className="result-buttons">
            <button className="btn-primary" onClick={onPlayAgain}>
              🔄 Play Again
            </button>
            <button className="btn-ghost" onClick={() => window.location.reload()}>
              📂 Load New CSV
            </button>
          </div>
        )}
      </div>
    </div>
  )
}
