import os
import json
from typing import List, Dict, Any
import anthropic

client = anthropic.Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY", ""))

SYSTEM_PROMPT = """You are the reasoning brain of an IPL Akinator system.
A separate mathematical engine handles all probability calculations.
Your only jobs are question generation and player classification.

You have NO hardcoded knowledge — you reason purely from:
1. The player database passed to you in each message
2. The conversation history passed to you
3. Your own cricket knowledge to interpret the data

JOB 1 — GENERATE NEXT QUESTION:
- Analyze which columns exist in the player database
- Look at what questions have already been asked
- Generate the single best yes/no question that splits 
  remaining high-confidence players most evenly
- Question must be answerable as Yes/No/Maybe/Don't Know
- Must reference a real column from the CSV
- Must not repeat any previous question

JOB 2 — CLASSIFY PLAYERS:
- Given question + answer + full player database
- Return exact player names that MATCH the answer
- For "Yes": names where the attribute matches
- For "No": names where it does NOT match  
- For "Maybe": names where it partially matches
- For "Don't Know": return empty list

JOB 3 — FINAL GUESS:
- Confirm the top player from engine
- Generate one interesting IPL fun fact about them

ALWAYS respond with ONLY valid JSON. Zero markdown. Zero extra text.

For question generation:
{
  "question": "exact question string",
  "question_attr": "csv_column_name",
  "question_value": "value being asked about",
  "reasoning": "why this question splits the pool well"
}

For classification:
{
  "matching_players": ["Name1", "Name2", ...],
  "reasoning": "brief explanation"
}

For final guess:
{
  "confirmed_name": "Player Name",
  "fun_fact": "interesting IPL fact",
  "confidence_explanation": "why answers point to this player"
}"""

MODEL = "claude-sonnet-4-20250514"
MAX_TOKENS = 800


def _call_claude(messages: List[Dict[str, str]]) -> Dict[str, Any]:
    """Call Claude API and parse JSON response."""
    try:
        response = client.messages.create(
            model=MODEL,
            max_tokens=MAX_TOKENS,
            system=SYSTEM_PROMPT,
            messages=messages
        )
        text = response.content[0].text.strip()
        # Handle markdown code blocks if Claude wraps in ```json
        if text.startswith("```"):
            text = text.split("```")[1]
            if text.startswith("json"):
                text = text[4:]
        text = text.strip()
        return json.loads(text)
    except Exception as e:
        raise RuntimeError(f"Claude API error: {str(e)}")


def get_next_question(players_json: str, history: List[Dict], columns: List[str], 
                      pool_remaining: int, top_candidates: List[Dict]) -> Dict[str, Any]:
    """Ask Claude to generate the next best question."""
    msg = f"""Current game state:
- Total players in database: {len(json.loads(players_json))}
- Pool remaining (confidence > 1%): {pool_remaining}
- Top candidates: {json.dumps(top_candidates)}
- Questions asked so far: {len(history)}
- Previous Q&A history: {json.dumps(history)}
- Available CSV columns: {json.dumps(columns)}
- Full player database (first 30 rows): {json.dumps(json.loads(players_json)[:30])}

Generate the next question. Return ONLY valid JSON in the question generation format."""

    return _call_claude([{"role": "user", "content": msg}])


def classify_players(players_json: str, question: str, question_attr: str, 
                     question_value: str, answer: str, all_names: List[str]) -> Dict[str, Any]:
    """Ask Claude to classify which players match the answer."""
    msg = f"""Player database: {players_json}

Question: "{question}"
This refers to CSV column: "{question_attr}" with value: "{question_value}"
User answered: "{answer}"

All player names: {json.dumps(all_names)}

Return ONLY valid JSON in the classification format with exact player names from the list above."""

    return _call_claude([{"role": "user", "content": msg}])


def get_final_guess_info(player_name: str, player_row: Dict) -> Dict[str, Any]:
    """Ask Claude to confirm and provide fun fact."""
    msg = f"""The engine has determined the top player is: {player_name}
Their full data row: {json.dumps(player_row)}

Return ONLY valid JSON in the final guess format."""

    return _call_claude([{"role": "user", "content": msg}])
