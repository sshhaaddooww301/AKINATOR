# 🏏 IPL Akinator

AI-powered cricket mind reader. Think of any IPL player, answer yes/no questions, and let the AI guess who it is.

## Architecture

- **Backend (Python/FastAPI)**: Bayesian probability engine + Claude AI for question generation
- **Frontend (React/Vite)**: Dark cricket-themed UI with live probability rankings
- **Zero Hardcoding**: All player data comes from uploaded CSV only

## Setup

### 1. Backend

```bash
cd backend
pip install -r requirements.txt
export ANTHROPIC_API_KEY=your_key_here  # Mac/Linux
# set ANTHROPIC_API_KEY=your_key_here   # Windows
uvicorn main:app --reload --port 8000
```

### 2. Frontend

```bash
cd frontend
npm install
npm run dev
# Opens at http://localhost:5173
```

## CSV Format

Your CSV must have a `name` column. All other columns are optional and will be used dynamically by the AI.

```csv
name,role,country,team,batting_style,bowling_style,is_active,image_url
MS Dhoni,WK-Batsman,India,CSK,Right-hand,Medium,Yes,https://...
Virat Kohli,Batsman,India,RCB,Right-hand,Medium,Yes,https://...
```

## How It Works

1. **Upload CSV** → Backend reads player data, creates Bayesian engine
2. **AI Generates Question** → Claude analyzes CSV columns + history to ask the best splitting question
3. **Bayesian Update** → Engine updates probabilities based on your Yes/No/Maybe/Don't Know
4. **Live Rankings** → Sidebar shows top 5 candidates with animated confidence bars
5. **Final Guess** → When confidence >= 80% or 10 questions reached, AI reveals the player with fun fact

## Project Structure

```
ipl-akinator/
├── backend/
│   ├── main.py          # FastAPI server + REST endpoints
│   ├── engine.py        # Pure math Bayesian engine
│   ├── ai_service.py    # Claude API calls
│   ├── models.py        # Pydantic models
│   └── requirements.txt
└── frontend/
    ├── src/
    │   ├── main.jsx
    │   ├── App.jsx
    │   ├── components/
    │   │   ├── UploadScreen.jsx
    │   │   ├── StartScreen.jsx
    │   │   ├── GameScreen.jsx
    │   │   ├── Sidebar.jsx
    │   │   └── ResultScreen.jsx
    │   ├── hooks/
    │   │   └── useGame.js
    │   └── api/
    │       └── client.js
    ├── index.css
    ├── index.html
    └── package.json
```

## Zero Hardcoding Guarantee

| File | Contains |
|------|----------|
| `engine.py` | Only math (Bayes, entropy, info gain). No player names, no cricket terms. |
| `ai_service.py` | Only Claude API calls. No math, no hardcoded cricket data. |
| `main.py` | Only glues engine + AI together. No cricket logic. |
| All `.jsx` files | Only render what API returns. No player arrays, no if/else cricket reasoning. |
