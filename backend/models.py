from pydantic import BaseModel, Field
from typing import List, Optional


class AnswerRequest(BaseModel):
    session_id: str
    question: str
    question_attr: str
    question_value: str
    answer: str = Field(..., pattern="^(Yes|No|Maybe|Don't Know)$")


class PlayerCandidate(BaseModel):
    name: str
    confidence: float
    initials: str
    key_attr: str
    image_url: Optional[str] = ""


class GameStats(BaseModel):
    entropy: float
    pool_remaining: int
    top_confidence: float
    questions_asked: int


class QuestionResponse(BaseModel):
    should_guess: bool
    question: Optional[str] = None
    question_attr: Optional[str] = None
    question_value: Optional[str] = None
    question_number: Optional[int] = None
    top_candidates: List[PlayerCandidate]
    stats: GameStats
    guess: Optional[dict] = None


class AnswerResponse(BaseModel):
    top_candidates: List[PlayerCandidate]
    stats: GameStats
    should_guess: bool
