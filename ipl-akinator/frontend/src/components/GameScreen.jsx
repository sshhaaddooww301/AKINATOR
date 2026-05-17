export default function GameScreen({ currentQuestion, loading, error, onAnswer, stats, questionNumber }) {
  const progress = Math.min((questionNumber / 12) * 100, 100)

  return (
    <div className="game-screen">
      <div className="game-header">
        <div className="progress-bar-container">
          <div className="progress-bar-fill" style={{ width: `${progress}%` }} />
        </div>
        <div className="game-meta">
          <span className="question-counter">Question {questionNumber} / 12</span>
          {stats?.top_confidence !== undefined && (
            <span className="confidence-pill">🎯 {stats.top_confidence}%</span>
          )}
          {stats?.entropy !== undefined && (
            <span className="entropy-label">Entropy: {stats.entropy} bits</span>
          )}
        </div>
      </div>

      {error && (
        <div className="game-error">{error}</div>
      )}

      <div className="question-card">
        {loading ? (
          <div className="thinking">
            <span className="thinking-dots">
              <span></span><span></span><span></span>
            </span>
            <p>🤖 AI is thinking...</p>
          </div>
        ) : (
          <>
            <p className="question-text">
              {currentQuestion?.question || "Loading question..."}
            </p>
            <div className="answer-grid">
              <button
                className="answer-btn btn-yes"
                onClick={() => onAnswer("Yes")}
                disabled={loading}
              >
                ✅ Yes
              </button>
              <button
                className="answer-btn btn-no"
                onClick={() => onAnswer("No")}
                disabled={loading}
              >
                ❌ No
              </button>
              <button
                className="answer-btn btn-maybe"
                onClick={() => onAnswer("Maybe")}
                disabled={loading}
              >
                🤔 Maybe
              </button>
              <button
                className="answer-btn btn-dontknow"
                onClick={() => onAnswer("Don't Know")}
                disabled={loading}
              >
                ❓ Don't Know
              </button>
            </div>
          </>
        )}
      </div>
    </div>
  )
}
