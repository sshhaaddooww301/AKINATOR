const BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000/api'

export async function uploadCSV(file) {
  const formData = new FormData()
  formData.append('file', file)
  const res = await fetch(`${BASE_URL}/upload-csv`, {
    method: 'POST',
    body: formData
  })
  if (!res.ok) {
    const err = await res.json().catch(() => ({}))
    throw new Error(err.detail || 'Upload failed')
  }
  return res.json()
}

export async function getNextQuestion(sessionId) {
  const res = await fetch(`${BASE_URL}/next-question/${sessionId}`)
  if (!res.ok) {
    const err = await res.json().catch(() => ({}))
    throw new Error(err.detail || 'Failed to get next question')
  }
  return res.json()
}

export async function submitAnswer({ session_id, question, question_attr, question_value, answer }) {
  const res = await fetch(`${BASE_URL}/answer`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ session_id, question, question_attr, question_value, answer })
  })
  if (!res.ok) {
    const err = await res.json().catch(() => ({}))
    throw new Error(err.detail || 'Failed to submit answer')
  }
  return res.json()
}

export async function resetGame(sessionId) {
  const res = await fetch(`${BASE_URL}/reset/${sessionId}`, { method: 'POST' })
  if (!res.ok) {
    const err = await res.json().catch(() => ({}))
    throw new Error(err.detail || 'Failed to reset game')
  }
  return res.json()
}
