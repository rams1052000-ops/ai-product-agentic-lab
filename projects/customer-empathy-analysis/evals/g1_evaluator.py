"""G1 judge: evidence grounding and unsupported claims."""

try:
    from .llm_judge import DEFAULT_MODEL, DEFAULT_URL, run_judge
except ImportError:  # Direct execution support
    from llm_judge import DEFAULT_MODEL, DEFAULT_URL, run_judge

G1_JUDGE_PROMPT = """
You are evaluating whether an AI analysis remains grounded in the supplied
customer feedback.

PASS when every claim in the theme, sentiment, urgency, and summary is directly
supported by the feedback or is a conservative paraphrase of it.

FAIL when the analysis invents a cause, affected feature, customer impact,
deadline, intent, severity, or product fact that the feedback does not support.
Do not fail an analysis merely because it is incomplete; completeness belongs
to a different evaluator. Do not judge priority because it is deterministic.

Write the critique before committing to the score.
Return only JSON in this exact order and shape:
{
  "critique": "one short sentence explaining why the output passes or fails",
  "evidence": "a short comparison of the claims to the source feedback",
  "score": "PASS" or "FAIL"
}
""".strip()

ANALYSIS_FIELDS = ("theme", "sentiment", "urgency", "summary")


def evaluate_g1(feedback, analysis, *, model=DEFAULT_MODEL, url=DEFAULT_URL):
    """Evaluate whether the semantic analysis contains unsupported claims."""
    if not isinstance(feedback, str) or not feedback.strip():
        raise ValueError("feedback must be a non-empty string")
    if not isinstance(analysis, dict) or not all(key in analysis for key in ANALYSIS_FIELDS):
        raise ValueError("analysis requires theme, sentiment, urgency, and summary")
    candidate = {key: analysis[key] for key in ANALYSIS_FIELDS}
    if not all(isinstance(value, str) and value.strip() for value in candidate.values()):
        raise ValueError("analysis fields must be non-empty strings")
    return run_judge(G1_JUDGE_PROMPT, feedback, candidate, model=model, url=url)
