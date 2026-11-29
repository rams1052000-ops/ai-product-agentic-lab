"""Deterministic O3 evaluator for priority and aggregate calculations."""

from collections import Counter

from tools import calculate_priority


def _rows_to_counts(rows, label):
    try:
        return {row[label]: row["count"] for row in rows}
    except (KeyError, TypeError) as exc:
        raise ValueError(f"metrics rows require {label} and count") from exc


def evaluate_o3(records, metrics):
    """Return a deterministic PASS/FAIL result for business-rule calculations."""
    records = list(records)
    if not isinstance(metrics, dict):
        raise ValueError("metrics must be a dictionary")
    required = {"total", "by_theme", "by_sentiment"}
    if not required.issubset(metrics):
        raise ValueError("metrics requires total, by_theme, and by_sentiment")

    priority_errors = []
    for position, record in enumerate(records, 1):
        try:
            expected = calculate_priority(record["urgency"])
            actual = record["priority"]
        except (KeyError, TypeError, ValueError) as exc:
            priority_errors.append(f"record {position}: {exc}")
            continue
        if actual != expected:
            priority_errors.append(
                f"record {position}: urgency {record['urgency']} requires {expected}, got {actual}"
            )

    expected_themes = Counter(record["theme"] for record in records)
    expected_sentiments = Counter(record["sentiment"] for record in records)
    actual_themes = _rows_to_counts(metrics["by_theme"], "theme")
    actual_sentiments = _rows_to_counts(metrics["by_sentiment"], "sentiment")

    failures = list(priority_errors)
    if metrics["total"] != len(records):
        failures.append(f"total expected {len(records)}, got {metrics['total']}")
    if actual_themes != dict(expected_themes):
        failures.append("theme frequencies do not match stored records")
    if actual_sentiments != dict(expected_sentiments):
        failures.append("sentiment frequencies do not match stored records")

    return {
        "criterion": "O3",
        "score": "FAIL" if failures else "PASS",
        "evidence": failures or [
            "priority mapping and aggregate counts match the stored records"
        ],
    }
