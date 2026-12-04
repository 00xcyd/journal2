import re

POSITIVE = {
    "good",
    "great",
    "finished",
    "learned",
    "fixed",
    "shipped",
    "happy",
    "progress",
    "solved",
    "clear",
}
NEGATIVE = {
    "stuck",
    "failed",
    "broken",
    "frustrated",
    "blocked",
    "confused",
    "error",
    "tired",
    "hard",
}


def analyze_entry(work: str, struggle: str, intention: str) -> dict:
    """A local, deterministic heuristic. It does not call an external model."""
    text = f"{work} {struggle} {intention}".lower()
    words = re.findall(r"[a-z0-9']+", text)
    positive = sum(word in POSITIVE for word in words)
    negative = sum(word in NEGATIVE for word in words)

    if positive > negative:
        sentiment = "positive"
    elif negative > positive:
        sentiment = "negative"
    else:
        sentiment = "neutral"

    topics = [
        label
        for label, value in (
            ("work", work),
            ("struggle", struggle),
            ("intention", intention),
        )
        if value.strip()
    ]

    summary = (
        f"{work.strip()[:120]} — {sentiment} tone, {len(words)} words. "
        f"Focus: {', '.join(topics) or 'none'}."
    )
    return {
        "sentiment": sentiment,
        "topics": topics,
        "summary": summary,
        "word_count": len(words),
        "source": "local-heuristic",
    }
