export default function Sidebar({ topCandidates, stats, isResult }) {
  const rankColors = ['#f5a623', '#00c864', '#3b82f6', '#6b7280', '#6b7280']

  return (
    <aside className="sidebar">
      <div className="sidebar-header">
        <span className="live-dot" />
        <h3>Live Rankings</h3>
        <p className="sidebar-subtitle">AI Probability Scores</p>
      </div>

      <div className="rankings-list">
        {topCandidates.length === 0 && (
          <div className="rankings-empty">
            Start answering to see live rankings
          </div>
        )}
        {topCandidates.map((c, idx) => {
          const color = rankColors[idx] || '#6b7280'
          const isTop = idx === 0
          return (
            <div key={c.name} className={`rank-row ${isTop ? 'rank-row-top' : ''}`}>
              <div className="rank-row-left">
                <span className="rank-num" style={{ color }}>{idx + 1}</span>
                <div className="rank-avatar" style={{ background: color }}>
                  {c.initials}
                </div>
                <div className="rank-info">
                  <span className="rank-name" style={isTop ? { color: '#f5a623' } : {}}>
                    {c.name}
                    {isTop && isResult && <span className="trophy">🏆</span>}
                  </span>
                  <span className="rank-attr">{c.key_attr}</span>
                </div>
              </div>
              <div className="rank-bar-wrap">
                <div className="rank-bar-bg">
                  <div
                    className="rank-bar-fill"
                    style={{
                      width: `${c.confidence}%`,
                      background: color,
                      transition: 'width 0.6s ease'
                    }}
                  />
                </div>
                <span className="rank-pct">{c.confidence}%</span>
              </div>
            </div>
          )
        })}
      </div>

      <div className="sidebar-stats">
        <div className="stat-row">
          <span>Pool:</span>
          <span>{stats?.pool_remaining ?? '-'} players</span>
        </div>
        <div className="stat-row">
          <span>Certainty:</span>
          <span>{stats?.top_confidence ?? '-'}%</span>
        </div>
        {stats?.entropy !== undefined && (
          <div className="stat-row">
            <span>Entropy:</span>
            <span>{stats.entropy} bits</span>
          </div>
        )}
      </div>
    </aside>
  )
}
