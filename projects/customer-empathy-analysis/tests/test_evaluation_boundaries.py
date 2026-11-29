from unittest.mock import patch

import pytest

from app import MAX_FEEDBACK_LENGTH, create_app
from database import (
    get_dashboard_metrics,
    get_feedback_items,
    init_db,
    save_feedback,
)
from llm_service import AnalysisError, _request_priority_tool, _validate_analysis


@pytest.fixture
def app(tmp_path):
    return create_app(
        {
            "TESTING": True,
            "SECRET_KEY": "test",
            "DATABASE": str(tmp_path / "test.db"),
        }
    )


def test_invalid_source_does_not_persist(app):
    response = app.test_client().post(
        "/analyze",
        data={"feedback": "The app is slow.", "source": "Unknown"},
        follow_redirects=True,
    )
    assert b"valid feedback source" in response.data
    assert get_dashboard_metrics(app.config["DATABASE"])["total"] == 0


def test_oversized_feedback_does_not_persist(app):
    response = app.test_client().post(
        "/analyze",
        data={"feedback": "x" * (MAX_FEEDBACK_LENGTH + 1), "source": "Review"},
        follow_redirects=True,
    )
    assert b"characters or fewer" in response.data
    assert get_dashboard_metrics(app.config["DATABASE"])["total"] == 0


def test_analysis_failure_does_not_persist(app):
    with patch("app.analyze_feedback", side_effect=AnalysisError("Try again.")):
        response = app.test_client().post(
            "/analyze",
            data={"feedback": "The app is slow.", "source": "Review"},
            follow_redirects=True,
        )
    assert b"Try again" in response.data
    assert get_dashboard_metrics(app.config["DATABASE"])["total"] == 0


@pytest.mark.parametrize(
    "analysis",
    [
        {"theme": "Performance", "sentiment": "Bad", "urgency": "High", "summary": "Slow."},
        {"theme": "Performance", "sentiment": "Negative", "urgency": "Critical", "summary": "Slow."},
        {"theme": "Performance", "sentiment": "Negative", "urgency": "High"},
        {"theme": "", "sentiment": "Negative", "urgency": "High", "summary": "Slow."},
    ],
)
def test_invalid_analysis_contract_is_rejected(analysis):
    with pytest.raises(AnalysisError):
        _validate_analysis(analysis)


@pytest.mark.parametrize(
    ("tool_calls", "message"),
    [
        ([], "did not request"),
        (
            [
                {"function": {"name": "calculate_priority", "arguments": {"urgency": "High"}}},
                {"function": {"name": "calculate_priority", "arguments": {"urgency": "High"}}},
            ],
            "did not request",
        ),
        (
            [
                {"function": {"name": "calculate_priority", "arguments": {"urgency": "Low"}}}
            ],
            "invalid input",
        ),
        (
            [
                {
                    "function": {
                        "name": "calculate_priority",
                        "arguments": {"urgency": "High", "extra": "value"},
                    }
                }
            ],
            "invalid input",
        ),
    ],
)
def test_priority_tool_boundary_rejects_invalid_requests(tool_calls, message):
    with patch(
        "llm_service._post_to_ollama",
        return_value={"message": {"tool_calls": tool_calls}},
    ):
        with pytest.raises(AnalysisError, match=message):
            _request_priority_tool("High")


def _analysis(theme, sentiment, urgency, priority):
    return {
        "theme": theme,
        "sentiment": sentiment,
        "urgency": urgency,
        "priority": priority,
        "summary": f"Summary for {theme}.",
    }


def test_database_filters_sorting_and_metrics_are_deterministic(tmp_path):
    database = str(tmp_path / "evaluation.db")
    init_db(database)
    save_feedback(database, "First", "Review", _analysis("Export", "Negative", "Low", "P3"))
    save_feedback(database, "Second", "Survey", _analysis("Search", "Positive", "High", "P1"))
    save_feedback(database, "Third", "Review", _analysis("Export", "Negative", "Medium", "P2"))

    export_items = get_feedback_items(database, theme="Export")
    assert [row["feedback"] for row in export_items] == ["Third", "First"]

    negative_items = get_feedback_items(database, sentiment="Negative", sort_by="oldest")
    assert [row["feedback"] for row in negative_items] == ["First", "Third"]

    urgency_items = get_feedback_items(database, sort_by="urgency")
    assert [row["urgency"] for row in urgency_items] == ["High", "Medium", "Low"]

    metrics = get_dashboard_metrics(database)
    assert metrics["total"] == 3
    assert {row["theme"]: row["count"] for row in metrics["by_theme"]} == {
        "Export": 2,
        "Search": 1,
    }
    assert {row["sentiment"]: row["count"] for row in metrics["by_sentiment"]} == {
        "Negative": 2,
        "Positive": 1,
    }
