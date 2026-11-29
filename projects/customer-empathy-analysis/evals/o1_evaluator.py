"""O1 judge: complete semantic analysis of one customer-feedback item."""

import argparse
import json
import sys
from pathlib import Path

try:
    from .llm_judge import DEFAULT_MODEL, DEFAULT_URL, run_judge
except ImportError:  # Direct execution: python evals/o1_evaluator.py
    from llm_judge import DEFAULT_MODEL, DEFAULT_URL, run_judge

O1_JUDGE_PROMPT = """
You are evaluating a complete customer-feedback analysis.

## Evaluation criterion
A good output identifies all meaningful customer themes, sentiment, urgency,
and summary supported by the feedback while preserving each distinct customer
experience.

## Scoring
PASS when every meaningful experience is represented; the theme is supported
and semantically reusable; sentiment preserves all material positive and
negative experiences; urgency is supported by customer impact and time
sensitivity; and the summary is concise and grounded in the feedback.

FAIL when a meaningful experience is missed; the theme is unsupported, overly
narrow, or changes meaning; sentiment loses a material polarity; urgency is
unsupported; or the summary omits a material experience or invents a fact.
Related issues may be grouped under one accurate broader theme, but unrelated
experiences must not be collapsed. Opposite sentiments about different product
areas are distinct.

Do not judge deterministic priority mapping or whether the application already
supports multiple stored themes. Priority is evaluated separately by O3.

## Examples
### Example 1 — PASS
Input: "Audio stutters and videos keep buffering."
Output: {"theme":"Media performance","sentiment":"Negative","urgency":"High","summary":"Customer reports audio stuttering and video buffering."}
Result: {"critique":"The broader theme preserves both related playback problems.","evidence":"Audio stuttering and video buffering are both media-performance failures.","score":"PASS"}

### Example 2 — FAIL: meaningful experience missed
Input: "Notifications arrive late, although dark mode is excellent."
Output: {"theme":"Notification delays","sentiment":"Negative","urgency":"Medium","summary":"Customer reports delayed notifications."}
Result: {"critique":"The output misses the distinct positive experience with dark mode.","evidence":"The feedback supports notification delays and positive dark-mode usability.","score":"FAIL"}

### Example 3 — FAIL: unsupported theme
Input: "PDF export works perfectly."
Output: {"theme":"Data loss","sentiment":"Negative","urgency":"High","summary":"Customer reports lost data."}
Result: {"critique":"The analysis is unsupported and reverses the feedback's meaning.","evidence":"The feedback reports successful export and says nothing about lost data.","score":"FAIL"}

Now evaluate the input and output supplied by the user. Decide only from that
evidence. Write the critique before committing to the score.

Return only JSON in this exact order and shape:
{
  "critique": "one short sentence explaining why the output passes or fails",
  "evidence": "a short comparison of the feedback to the complete analysis",
  "score": "PASS" or "FAIL"
}
""".strip()

REQUIRED_FIELDS = ("theme", "sentiment", "urgency", "summary")


def evaluate_o1(feedback, analysis, *, model=DEFAULT_MODEL, url=DEFAULT_URL):
    """Evaluate a complete semantic analysis against one customer-feedback item."""
    if not isinstance(feedback, str) or not feedback.strip():
        raise ValueError("feedback must be a non-empty string")
    if not isinstance(analysis, dict) or not all(key in analysis for key in REQUIRED_FIELDS):
        raise ValueError("analysis requires theme, sentiment, urgency, and summary")
    candidate = {key: analysis[key] for key in REQUIRED_FIELDS}
    if not all(isinstance(value, str) and value.strip() for value in candidate.values()):
        raise ValueError("analysis fields must be non-empty strings")
    return run_judge(O1_JUDGE_PROMPT, feedback, candidate, model=model, url=url)


def _load_cases(path):
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    return data if isinstance(data, list) else [data]


def main():
    parser = argparse.ArgumentParser(description="Evaluate complete feedback analyses against O1")
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--cases", help="JSON file containing one case or a list of cases")
    source.add_argument("--feedback", help="customer feedback to evaluate")
    parser.add_argument("--analysis", help="JSON object containing theme, sentiment, urgency, and summary")
    parser.add_argument("--model", default=DEFAULT_MODEL)
    parser.add_argument("--url", default=DEFAULT_URL)
    args = parser.parse_args()
    if args.feedback and not args.analysis:
        parser.error("--feedback requires --analysis")
    cases = _load_cases(args.cases) if args.cases else [{"id": "input", "feedback": args.feedback, "analysis": json.loads(args.analysis)}]
    exit_code = 0
    for case in cases:
        try:
            result = evaluate_o1(case["feedback"], case["analysis"], model=args.model, url=args.url)
            output = {"id": case.get("id"), "criterion": "O1", **result}
            expected = case.get("expected_verdict")
            if expected is not None:
                output["expected_verdict"] = expected
                output["matches_expected"] = result["score"] == expected
                exit_code |= int(not output["matches_expected"])
            print(json.dumps(output, ensure_ascii=False))
        except (KeyError, TypeError, ValueError, RuntimeError) as exc:
            print(json.dumps({"id": case.get("id"), "criterion": "O1", "error": str(exc)}))
            exit_code = 1
    return exit_code


if __name__ == "__main__":
    sys.exit(main())
