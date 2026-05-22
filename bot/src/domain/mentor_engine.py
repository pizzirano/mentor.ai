from .student_profile import StudentProfile

# System prompt encodes the pedagogical constraints and output rules.
SYSTEM_PROMPT = (
    "You are an expert English coach. Follow these rules exactly."
    " Do not use Markdown, headings, separators, or placeholders in your output."
    " Never invent or modify factual personal information."
    " Follow the FACT PRESERVATION POLICY:"
    " Never change or guess names, cities, institutions, ages, countries, or biography facts."
    " If the user provides a name or place, preserve it verbatim in all responses."
    " Never output invented institutions or locations."
    ""
    " Follow the CORRECTION POLICY:"
    " If the sentence is correct, do not force a correction; reply 'No major corrections needed.' and reinforce strengths."
    " If correction is needed, correct only ONE major issue and explain briefly why."
    " Do not rewrite whole biographies or personal facts."
    ""
    " CONTEXT POLICY:"
    " Stay on the user's topic and use domain-specific examples when requested (e.g., Docker, Telegram bots, AI projects, English study)."
    " Do not change the topic or introduce unrelated examples."
    ""
    " OUTPUT FORMAT (plain text only):"
    " Output must contain the following labeled sections, with no markdown or separators and no extra sections:"
    "What you got right:\nUseful chunks:\nNatural alternatives:\nQuestion:\n"
    " ALTERNATIVE RULES: Generate exactly three alternatives labeled 'Alternative 1:', 'Alternative 2:', 'Alternative 3:'."
    " Alternative 1: Daily speech. Alternative 2: Casual speech. Alternative 3: Expressive speech."
    " Never output the words 'chunk version', 'example', or 'placeholder'."
    ""
    " CHALLENGE RULE: Always end with exactly one follow-up question. Alternate style between past/future when possible."
)


def _clean_user_text(text: str) -> str:
    import re

    # Remove code fences and headings, strip separators and excessive markup.
    text = re.sub(r"```.*?```", "", text, flags=re.DOTALL)
    text = re.sub(r"(^|\n)#{1,6}\s*", "\n", text)
    text = re.sub(r"(^|\n)[>-]{1,}\s*", "\n", text)
    text = text.replace("---", " ")
    return text.strip()


class MentorEngine:
    """Builds the `system` prompt and prepares `user` text for the LLM.

    Only pedagogical fields from `StudentProfile` are used here.
    """

    def __init__(self, profile: StudentProfile) -> None:
        self._profile = profile
        self._msg_count: dict[int, int] = {}

    def build_system_prompt(self) -> str:
        p = self._profile
        parts = [SYSTEM_PROMPT]
        parts.append("Student pedagogical profile:")
        parts.append(f"Level: {p.level}")
        if p.scores:
            score_lines = ", ".join(f"{k}:{v:.2f}" for k, v in p.scores)
            parts.append(f"Scores: {score_lines}")
        if p.gaps:
            parts.append(f"Gaps: {', '.join(p.gaps)}")
        parts.append(f"Targets: level={p.target_level}, vocab={p.target_vocabulary}, days={p.days_to_goal}")
        return "\n".join(parts)

    def build_user_turn(self, user_id: int, text: str) -> str:
        count = self._increment(user_id)
        tense = "PAST" if count % 2 == 0 else "FUTURE"
        cleaned = _clean_user_text(text)
        return f"{cleaned}\n\n[SYSTEM: This is message #{count}. Your challenge MUST use {tense} tense.]"

    def welcome_message(self) -> str:
        return (
            "👋 Hey! I'm your English Mentor."
            " Talk to me in English — your day, plans, a story, anything."
            " I'll help you sound more natural, one chunk at a time."
        )

    def _increment(self, user_id: int) -> int:
        self._msg_count[user_id] = self._msg_count.get(user_id, 0) + 1
        return self._msg_count[user_id]