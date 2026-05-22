from dataclasses import dataclass, replace
from typing import Tuple


@dataclass(frozen=True)
class StudentProfile:
    """Immutable pedagogical profile for the MentorEngine.

    This class intentionally excludes personal/biographical data
    (names, locations, institutions). It stores only learning-related
    metrics used to compose system prompts for the LLM.
    """
    id: str
    level: str = "A2"
    # Scores are immutable tuples of (metric, value) with value in [0,1].
    scores: Tuple[Tuple[str, float], ...] = (
        ("grammar", 0.93),
        ("pronunciation", 0.79),
        ("naturalness", 0.41),
        ("comprehension", 0.57),
    )

    # Replace weak assumptions with concrete pedagogical gaps
    gaps: Tuple[str, ...] = (
        "natural chunk usage",
        "PT->EN direct translation",
        "fluency under speaking pressure",
    )

    target_level: str = "B1"
    target_vocabulary: int = 3500
    days_to_goal: int = 60

    # --- helper methods -------------------------------------------------
    def with_updated_scores(self, scores: Tuple[Tuple[str, float], ...]) -> "StudentProfile":
        return replace(self, scores=tuple(scores))

    def add_gap(self, gap: str) -> "StudentProfile":
        new_gaps = tuple(list(self.gaps) + [gap])
        return replace(self, gaps=new_gaps)

    def set_targets(self, level: str, vocab: int, days: int) -> "StudentProfile":
        return replace(self, target_level=level, target_vocabulary=vocab, days_to_goal=days)


