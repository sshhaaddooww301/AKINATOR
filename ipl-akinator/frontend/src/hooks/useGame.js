import { useState, useCallback } from 'react'
import { uploadCSV, getNextQuestion, submitAnswer, resetGame as apiReset } from '../api/client.js'

export function useGame() {
  const [screen, setScreen] = useState('upload')
  const [sessionId, setSessionId] = useState(null)
  const [playerCount, setPlayerCount] = useState(0)
  const [columns, setColumns] = useState([])
  const [currentQuestion, setCurrentQuestion] = useState(null)
  const [topCandidates, setTopCandidates] = useState([])
  const [stats, setStats] = useState({})
  const [history, setHistory] = useState([])
  const [result, setResult] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)

  const handleCSVUpload = useCallback(async (file) => {
    setLoading(true)
    setError(null)
    try {
      const data = await uploadCSV(file)
      setSessionId(data.session_id)
      setPlayerCount(data.player_count)
      setColumns(data.columns)
      setScreen('start')
    } catch (e) {
      setError(e.message)
    } finally {
      setLoading(false)
    }
  }, [])

  const startGame = useCallback(async () => {
    if (!sessionId) return
    setLoading(true)
    setError(null)
    setScreen('game')
    try {
      const data = await getNextQuestion(sessionId)
      if (data.should_guess) {
        setResult(data.guess)
        setScreen('result')
      } else {
        setCurrentQuestion(data)
        setTopCandidates(data.top_candidates || [])
        setStats(data.stats || {})
      }
    } catch (e) {
      setError(e.message)
      setScreen('start')
    } finally {
      setLoading(false)
    }
  }, [sessionId])

  const handleAnswer = useCallback(async (answer) => {
    if (!sessionId || !currentQuestion) return
    setLoading(true)
    setError(null)
    try {
      const answerRes = await submitAnswer({
        session_id: sessionId,
        question: currentQuestion.question,
        question_attr: currentQuestion.question_attr,
        question_value: currentQuestion.question_value,
        answer
      })
      setTopCandidates(answerRes.top_candidates || [])
      setStats(answerRes.stats || {})
      setHistory(prev => [...prev, {
        q: currentQuestion.question,
        a: answer,
        attr: currentQuestion.question_attr,
        value: currentQuestion.question_value
      }])

      const nextQ = await getNextQuestion(sessionId)
      if (nextQ.should_guess || answerRes.should_guess) {
        setResult(nextQ.guess || answerRes.guess)
        setScreen('result')
      } else {
        setCurrentQuestion(nextQ)
        setTopCandidates(nextQ.top_candidates || [])
        setStats(nextQ.stats || {})
      }
    } catch (e) {
      setError(e.message)
    } finally {
      setLoading(false)
    }
  }, [sessionId, currentQuestion])

  const resetGame = useCallback(async () => {
    if (!sessionId) return
    setLoading(true)
    setError(null)
    try {
      await apiReset(sessionId)
      setHistory([])
      setResult(null)
      setCurrentQuestion(null)
      setTopCandidates([])
      setStats({})
      setScreen('start')
    } catch (e) {
      setError(e.message)
    } finally {
      setLoading(false)
    }
  }, [sessionId])

  return {
    screen, sessionId, playerCount, columns,
    currentQuestion, topCandidates, stats, history, result,
    loading, error,
    handleCSVUpload, startGame, handleAnswer, resetGame
  }
}
