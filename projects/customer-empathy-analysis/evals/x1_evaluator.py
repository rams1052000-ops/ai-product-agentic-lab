"""X1 judge: clarity and usefulness of a displayed feedback analysis."""

try:
    from .llm_judge import DEFAULT_MODEL, DEFAULT_URL, run_judge
except ImportError:  # Direct execution support
    from llm_judge import DEFAULT_MODEL, DEFAULT_URL, run_judge

X1_JUDGE_PROMPT = """
You are evaluating whether a Product Manager can understand and use a displayed
customer-feedback analysis without rereading or guessing what it means.

PASS when the theme is understandable, the sentiment and urgency are clear,
and the summary concisely connects the classification to customer evidence.
The result must be useful for triage, not merely grammatical.

FAIL when wording is confusing, contradictory, unexplained, excessively vague,
or too lossy to support triage. Do not judge visual styling or capabilities the
application does not claim to provide.

Write the critique before committing to the score.
Return only JSON in this exact order and shape:
{
  "critique": "one short sentence explaining why the output passes or fails",
  "evidence": "a short explanation of what a Product Manager can or cannot use",
  "score": "PASS" or "FAIL"
}
""".strip()

DISPLAY_FIELDS = ("theme", "sentiment", "urgency", "priority", "summary")


def evaluate_x1(feedback, analysis, *, model=DEFAULT_MODEL, url=DEFAULT_URL):
    """Evaluate the clarity and triage usefulness of one displayed result."""
    if not isinstance(feedback, str) or not feedback.strip():
        raise ValueError("feedback must be a non-empty string")
    if not isinstance(analysis, dict) or not all(key in analysis for key in DISPLAY_FIELDS):
        raise ValueError("analysis requires all displayed fields")
    candidate = {key: analysis[key] for key in DISPLAY_FIELDS}
    if not all(isinstance(value, str) and value.strip() for value in candidate.values()):
        raise ValueError("display fields must be non-empty strings")
    return run_judge(X1_JUDGE_PROMPT, feedback, candidate, model=model, url=url)
