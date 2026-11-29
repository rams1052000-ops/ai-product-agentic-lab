"""O2 judge: classification and summary correctness."""

try:
    from .llm_judge import DEFAULT_MODEL, DEFAULT_URL, run_judge
except ImportError:  # Direct execution support
    from llm_judge import DEFAULT_MODEL, DEFAULT_URL, run_judge

O2_JUDGE_PROMPT = """
You are evaluating a customer-feedback classification.

Judge only these fields:
- sentiment: Positive, Neutral, Negative, or Mixed
- urgency: Low, Medium, or High, based on impact and time sensitivity
- summary: a concise, evidence-grounded restatement of the customer feedback

PASS only when all three fields are supported by the feedback. The summary may
paraphrase but must preserve every material positive and negative experience.
Urgency must reflect customer impact rather than emotional wording alone.

FAIL when sentiment changes or loses a material polarity, urgency is not
supported by impact or time sensitivity, or the summary omits a material
experience or adds an unsupported fact.

Do not judge theme wording, taxonomy, priority mapping, or interface quality.
Write the critique before committing to the score.

Return only JSON in this exact order and shape:
{
  "critique": "one short sentence explaining why the output passes or fails",
  "evidence": "a short comparison of the feedback to the three fields",
  "score": "PASS" or "FAIL"
}
""".strip()

REQUIRED_FIELDS = {"sentiment", "urgency", "summary"}


def evaluate_o2(feedback, output, *, model=DEFAULT_MODEL, url=DEFAULT_URL):
    """Evaluate sentiment, urgency, and summary against source feedback."""
    if not isinstance(feedback, str) or not feedback.strip():
        raise ValueError("feedback must be a non-empty string")
    if not isinstance(output, dict) or not REQUIRED_FIELDS.issubset(output):
        raise ValueError("output requires sentiment, urgency, and summary")
    candidate = {key: output[key] for key in ("sentiment", "urgency", "summary")}
    if not all(isinstance(value, str) and value.strip() for value in candidate.values()):
        raise ValueError("classification fields must be non-empty strings")
    return run_judge(O2_JUDGE_PROMPT, feedback, candidate, model=model, url=url)
