import { useGame } from './hooks/useGame.js'
import UploadScreen from './components/UploadScreen.jsx'
import StartScreen from './components/StartScreen.jsx'
import GameScreen from './components/GameScreen.jsx'
import Sidebar from './components/Sidebar.jsx'
import ResultScreen from './components/ResultScreen.jsx'

export default function App() {
  const {
    screen, playerCount, columns,
    currentQuestion, topCandidates, stats, history, result,
    loading, error,
    handleCSVUpload, startGame, handleAnswer, resetGame
  } = useGame()

  return (
    <div className="app-root">
      {screen === 'upload' && (
        <UploadScreen
          onUpload={handleCSVUpload}
          loading={loading}
          error={error}
          playerCount={playerCount}
          columns={columns}
        />
      )}
      {screen === 'start' && (
        <StartScreen
          playerCount={playerCount}
          columns={columns}
          onStart={startGame}
        />
      )}
      {screen === 'game' && (
        <div className="game-layout">
          <div className="game-main">
            <GameScreen
              currentQuestion={currentQuestion}
              loading={loading}
              error={error}
              onAnswer={handleAnswer}
              stats={stats}
              questionNumber={currentQuestion?.question_number || 0}
            />
          </div>
          <Sidebar
            topCandidates={topCandidates}
            stats={stats}
            isResult={false}
          />
        </div>
      )}
      {screen === 'result' && (
        <div className="game-layout">
          <div className="game-main">
            <ResultScreen
              result={result}
              history={history}
              onPlayAgain={resetGame}
            />
          </div>
          <Sidebar
            topCandidates={topCandidates}
            stats={stats}
            isResult={true}
          />
        </div>
      )}
    </div>
  )
}
