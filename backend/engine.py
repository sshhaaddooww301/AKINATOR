import math
import pandas as pd
from typing import List, Dict, Optional


class PlayerScore:
    def __init__(self, name: str, confidence: float, initials: str, key_attr: str, image_url: str = ""):
        self.name = name
        self.confidence = confidence
        self.initials = initials
        self.key_attr = key_attr
        self.image_url = image_url


class BayesianEngine:
    def __init__(self, df: pd.DataFrame):
        self.df = df.copy()
        self.players = self.df["name"].tolist()
        self.n = len(self.players)

        # Uniform prior
        self.scores = {name: 1.0 / self.n for name in self.players}
        self.priors = {name: 1.0 / self.n for name in self.players}

        # Store full row data for each player
        self.player_data = {}
        for _, row in self.df.iterrows():
            self.player_data[row["name"]] = row.to_dict()

        self.questions_asked = 0
        self.entropy_history = []
        self.initial_entropy = self.current_entropy()

    def update(self, question_attr: str, answer: str, matching_names: List[str]) -> None:
        """
        Update scores using Bayes theorem.
        Likelihoods are pure math constants, not cricket data.
        """
        likelihood_map = {
            "Yes": (0.95, 0.05),
            "No": (0.05, 0.95),
            "Maybe": (0.65, 0.35),
            "Don't Know": (0.50, 0.50)
        }

        match_likelihood, non_match_likelihood = likelihood_map.get(answer, (0.50, 0.50))

        # Apply Bayes: P(player|answer) ∝ P(answer|player) × P(player)
        for name in self.players:
            prior = self.scores[name]
            if name in matching_names:
                likelihood = match_likelihood
            else:
                likelihood = non_match_likelihood
            self.scores[name] = prior * likelihood

        # Normalize so all scores sum to 1.0
        total = sum(self.scores.values())
        if total > 0:
            self.scores = {k: v / total for k, v in self.scores.items()}
        else:
            # Fallback to uniform if something went wrong
            self.scores = {name: 1.0 / self.n for name in self.players}

        self.questions_asked += 1
        self.entropy_history.append(self.current_entropy())

    def current_entropy(self) -> float:
        """Shannon entropy: H = -Σ p(x) × log2(p(x))"""
        entropy = 0.0
        for score in self.scores.values():
            if score > 1e-10:
                entropy -= score * math.log2(score)
        return entropy

    def information_gain(self, attr: str, value: str) -> float:
        """
        Calculate expected information gain for a potential question.
        IG = H(current) - E[H(after asking this question)]
        """
        current_h = self.current_entropy()

        # Count how many players match this attribute-value
        matching_count = 0
        for name in self.players:
            row = self.player_data[name]
            if attr in row and str(row[attr]).strip().lower() == str(value).strip().lower():
                matching_count += 1

        non_matching_count = self.n - matching_count

        if matching_count == 0 or non_matching_count == 0:
            return 0.0

        # Probability of Yes answer
        p_yes = matching_count / self.n
        p_no = non_matching_count / self.n

        # Simulate entropy after Yes
        scores_yes = {}
        for name in self.players:
            row = self.player_data[name]
            if attr in row and str(row[attr]).strip().lower() == str(value).strip().lower():
                scores_yes[name] = self.scores[name] * 0.95
            else:
                scores_yes[name] = self.scores[name] * 0.05
        total_yes = sum(scores_yes.values())
        if total_yes > 0:
            scores_yes = {k: v / total_yes for k, v in scores_yes.items()}

        h_yes = 0.0
        for score in scores_yes.values():
            if score > 1e-10:
                h_yes -= score * math.log2(score)

        # Simulate entropy after No
        scores_no = {}
        for name in self.players:
            row = self.player_data[name]
            if attr in row and str(row[attr]).strip().lower() == str(value).strip().lower():
                scores_no[name] = self.scores[name] * 0.05
            else:
                scores_no[name] = self.scores[name] * 0.95
        total_no = sum(scores_no.values())
        if total_no > 0:
            scores_no = {k: v / total_no for k, v in scores_no.items()}

        h_no = 0.0
        for score in scores_no.values():
            if score > 1e-10:
                h_no -= score * math.log2(score)

        expected_h = p_yes * h_yes + p_no * h_no
        return current_h - expected_h

    def top_n(self, n: int = 5) -> List[PlayerScore]:
        """Return top N players sorted by confidence descending."""
        sorted_players = sorted(self.scores.items(), key=lambda x: x[1], reverse=True)
        result = []
        for name, confidence in sorted_players[:n]:
            row = self.player_data[name]
            # Extract initials
            initials = "".join([word[0].upper() for word in str(name).split() if word])
            # Extract key_attr from any 2 available columns (skip name, image_url)
            cols = [c for c in self.df.columns if c not in ["name", "image_url"]]
            key_parts = []
            for col in cols[:2]:
                if col in row:
                    key_parts.append(str(row[col]))
            key_attr = " · ".join(key_parts) if key_parts else ""
            image_url = str(row.get("image_url", "")) if "image_url" in row else ""
            result.append(PlayerScore(name, confidence, initials, key_attr, image_url))
        return result

    def should_guess(self) -> bool:
        """Return True if confident enough or max questions reached."""
        top = self.top_n(1)
        if top and top[0].confidence >= 0.80:
            return True
        if self.questions_asked >= 10:
            return True
        return False

    def pool_remaining(self) -> int:
        """Count players where confidence > 0.01."""
        return sum(1 for score in self.scores.values() if score > 0.01)

    def get_stats(self) -> Dict:
        """Return dict with entropy, pool_remaining, top_confidence, questions_asked, entropy_reduction."""
        top = self.top_n(1)
        top_confidence = top[0].confidence if top else 0.0
        entropy_reduction = self.initial_entropy - self.current_entropy()
        return {
            "entropy": round(self.current_entropy(), 4),
            "pool_remaining": self.pool_remaining(),
            "top_confidence": round(top_confidence * 100, 1),
            "questions_asked": self.questions_asked,
            "entropy_reduction": round(entropy_reduction, 4)
        }

    def reset(self):
        """Reset engine to fresh state while keeping data."""
        self.scores = {name: 1.0 / self.n for name in self.players}
        self.questions_asked = 0
        self.entropy_history = []
        self.initial_entropy = self.current_entropy()
