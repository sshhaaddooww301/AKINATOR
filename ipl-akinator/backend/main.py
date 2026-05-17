import uuid
import json
from typing import Dict, List
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import pandas as pd

from engine import BayesianEngine
import ai_service
from models import AnswerRequest, QuestionResponse, AnswerResponse, PlayerCandidate, GameStats

app = FastAPI(title="IPL Akinator Backend")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# In-memory sessions
sessions: Dict[str, Dict] = {}


def _format_top_candidates(engine: BayesianEngine, n: int = 5) -> List[Dict]:
    top = engine.top_n(n)
    result = []
    for p in top:
        result.append({
            "name": p.name,
            "confidence": round(p.confidence * 100, 1),
            "initials": p.initials,
            "key_attr": p.key_attr,
            "image_url": p.image_url
        })
    return result


@app.post("/api/upload-csv")
async def upload_csv(file: UploadFile = File(...)):
    try:
        contents = await file.read()
        # Save temporarily and read with pandas
        import tempfile
        with tempfile.NamedTemporaryFile(mode="wb", suffix=".csv", delete=False) as tmp:
            tmp.write(contents)
            tmp_path = tmp.name

        df = pd.read_csv(tmp_path)
        # Strip and lowercase all column names
        df.columns = [c.strip().lower() for c in df.columns]

        if "name" not in df.columns:
            raise HTTPException(status_code=400, detail="CSV must contain a 'name' column")

        # Ensure name column is string
        df["name"] = df["name"].astype(str)

        session_id = str(uuid.uuid4())
        engine = BayesianEngine(df)

        sessions[session_id] = {
            "engine": engine,
            "players_json": df.to_json(orient="records"),
            "columns": df.columns.tolist(),
            "history": [],
            "question_count": 0
        }

        return {
            "session_id": session_id,
            "player_count": len(df),
            "columns": df.columns.tolist()
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"CSV parse error: {str(e)}")


@app.get("/api/next-question/{session_id}")
async def next_question(session_id: str):
    if session_id not in sessions:
        raise HTTPException(status_code=404, detail="Session not found")

    session = sessions[session_id]
    engine = session["engine"]

    if engine.should_guess() or session["question_count"] >= 10:
        # Final guess
        top = engine.top_n(1)
        if not top:
            raise HTTPException(status_code=500, detail="No candidates found")

        player = top[0]
        player_row = engine.player_data.get(player.name, {})

        try:
            guess_info = ai_service.get_final_guess_info(player.name, player_row)
        except Exception as e:
            guess_info = {
                "confirmed_name": player.name,
                "fun_fact": "A legendary IPL player!",
                "confidence_explanation": "Top probability match."
            }

        stats = engine.get_stats()
        top_candidates = _format_top_candidates(engine)

        return QuestionResponse(
            should_guess=True,
            top_candidates=[PlayerCandidate(**c) for c in top_candidates],
            stats=GameStats(**stats),
            guess={
                "confirmed_name": guess_info.get("confirmed_name", player.name),
                "fun_fact": guess_info.get("fun_fact", ""),
                "confidence_explanation": guess_info.get("confidence_explanation", ""),
                "row": player_row,
                "confidence": round(player.confidence * 100, 1),
                "initials": player.initials,
                "image_url": player.image_url
            }
        )
    else:
        # Get next question from AI
        top_candidates = _format_top_candidates(engine)
        stats = engine.get_stats()

        try:
            q_data = ai_service.get_next_question(
                players_json=session["players_json"],
                history=session["history"],
                columns=session["columns"],
                pool_remaining=engine.pool_remaining(),
                top_candidates=top_candidates
            )
        except Exception as e:
            # Fallback question if AI fails
            q_data = {
                "question": "Is this player from India?",
                "question_attr": "country",
                "question_value": "India",
                "reasoning": "Fallback question."
            }

        return QuestionResponse(
            should_guess=False,
            question=q_data.get("question", ""),
            question_attr=q_data.get("question_attr", ""),
            question_value=q_data.get("question_value", ""),
            question_number=session["question_count"] + 1,
            top_candidates=[PlayerCandidate(**c) for c in top_candidates],
            stats=GameStats(**stats)
        )


@app.post("/api/answer")
async def answer(req: AnswerRequest):
    if req.session_id not in sessions:
        raise HTTPException(status_code=404, detail="Session not found")

    session = sessions[req.session_id]
    engine = session["engine"]
    all_names = engine.players

    # Classify players via AI
    try:
        classification = ai_service.classify_players(
            players_json=session["players_json"],
            question=req.question,
            question_attr=req.question_attr,
            question_value=req.question_value,
            answer=req.answer,
            all_names=all_names
        )
        matching_names = classification.get("matching_players", [])
    except Exception as e:
        # Fallback: simple string match
        df = pd.read_json(session["players_json"])
        if req.question_attr in df.columns:
            if req.answer == "Yes":
                mask = df[req.question_attr].astype(str).str.strip().str.lower() == req.question_value.strip().lower()
                matching_names = df[mask]["name"].tolist()
            elif req.answer == "No":
                mask = df[req.question_attr].astype(str).str.strip().str.lower() != req.question_value.strip().lower()
                matching_names = df[mask]["name"].tolist()
            else:
                matching_names = []
        else:
            matching_names = []

    # Update engine
    engine.update(req.question_attr, req.answer, matching_names)

    # Record history
    session["history"].append({
        "question": req.question,
        "question_attr": req.question_attr,
        "question_value": req.question_value,
        "answer": req.answer
    })
    session["question_count"] += 1

    top_candidates = _format_top_candidates(engine)
    stats = engine.get_stats()

    return AnswerResponse(
        top_candidates=[PlayerCandidate(**c) for c in top_candidates],
        stats=GameStats(**stats),
        should_guess=engine.should_guess()
    )


@app.post("/api/reset/{session_id}")
async def reset(session_id: str):
    if session_id not in sessions:
        raise HTTPException(status_code=404, detail="Session not found")

    session = sessions[session_id]
    session["engine"].reset()
    session["history"] = []
    session["question_count"] = 0

    return {"message": "Game reset successfully"}
