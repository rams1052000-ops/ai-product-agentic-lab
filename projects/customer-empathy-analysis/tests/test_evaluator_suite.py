from unittest.mock import patch

import pytest

from evals.g1_evaluator import evaluate_g1
from evals.o2_evaluator import evaluate_o2
from evals.o3_evaluator import evaluate_o3
from evals.x1_evaluator import evaluate_x1


JUDGE_RESULT = {
    "critique": "The fields are supported.",
    "evidence": "The output matches the feedback.",
    "score": "PASS",
}


def test_o2_uses_focused_judge_contract():
    output = {
        "sentiment": "Negative",
        "urgency": "High",
        "summary": "Customer reports complete data loss.",
    }
    with patch("evals.o2_evaluator.run_judge", return_value=JUDGE_RESULT) as judge:
        assert evaluate_o2("All my saved data disappeared.", output) == JUDGE_RESULT
    assert judge.call_args.args[1] == "All my saved data disappeared."
    assert judge.call_args.args[2] == output


def test_o2_requires_all_fields():
    with pytest.raises(ValueError, match="requires"):
        evaluate_o2("Feedback", {"sentiment": "Neutral"})


def test_g1_uses_source_feedback_as_evidence():
    analysis = {
        "theme": "App Usage",
        "sentiment": "Neutral",
        "urgency": "Low",
        "summary": "Customer reports using the application.",
    }
    with patch("evals.g1_evaluator.run_judge", return_value=JUDGE_RESULT) as judge:
        assert evaluate_g1("I used the app yesterday.", analysis) == JUDGE_RESULT
    assert judge.call_args.args[1] == "I used the app yesterday."


def test_x1_requires_every_displayed_field():
    with pytest.raises(ValueError, match="displayed fields"):
        evaluate_x1("Feedback", {"theme": "General Feedback"})


def test_x1_sends_priority_with_displayed_result():
    analysis = {
        "theme": "Data Loss",
        "sentiment": "Negative",
        "urgency": "High",
        "priority": "P1",
        "summary": "Customer reports complete data loss.",
    }
    with patch("evals.x1_evaluator.run_judge", return_value=JUDGE_RESULT) as judge:
        assert evaluate_x1("All my saved data disappeared.", analysis) == JUDGE_RESULT
    assert judge.call_args.args[2]["priority"] == "P1"


def _metrics(records):
    themes = {}
    sentiments = {}
    for record in records:
        themes[record["theme"]] = themes.get(record["theme"], 0) + 1
        sentiments[record["sentiment"]] = sentiments.get(record["sentiment"], 0) + 1
    return {
        "total": len(records),
        "by_theme": [{"theme": key, "count": value} for key, value in themes.items()],
        "by_sentiment": [
            {"sentiment": key, "count": value} for key, value in sentiments.items()
        ],
    }


def test_o3_passes_correct_priority_and_aggregates():
    records = [
        {
            "theme": "Data Loss",
            "sentiment": "Negative",
            "urgency": "High",
            "priority": "P1",
        },
        {
            "theme": "Data Loss",
            "sentiment": "Negative",
            "urgency": "Medium",
            "priority": "P2",
        },
    ]
    result = evaluate_o3(records, _metrics(records))
    assert result["score"] == "PASS"


def test_o3_fails_incorrect_priority_and_counts():
    records = [
        {
            "theme": "Data Loss",
            "sentiment": "Negative",
            "urgency": "High",
            "priority": "P3",
        }
    ]
    metrics = _metrics(records)
    metrics["total"] = 2
    result = evaluate_o3(records, metrics)
    assert result["score"] == "FAIL"
    assert any("requires P1" in item for item in result["evidence"])
    assert any("total expected 1" in item for item in result["evidence"])
