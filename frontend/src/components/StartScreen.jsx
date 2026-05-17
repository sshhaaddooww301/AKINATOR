export default function StartScreen({ playerCount, columns, onStart }) {
  return (
    <div className="start-screen">
      <div className="start-center">
        <h1 className="upload-logo">🏏 IPL AKINATOR</h1>
        <p className="upload-subtitle">AI-Powered Cricket Mind Reader</p>
        <div className="start-info">
          <div className="upload-check">✅</div>
          <p className="upload-count">{playerCount} players loaded</p>
          <p className="upload-cols">Columns: {columns.join(', ')}</p>
        </div>
        <button className="btn-primary upload-start-btn" onClick={onStart}>
          START GAME →
        </button>
        <p className="start-instructions">
          Think of any IPL player from the loaded database.<br />
          The AI will ask you yes/no questions to guess who it is.
        </p>
      </div>
    </div>
  )
}
