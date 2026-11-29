# O1 Judge Calibration Log

## V1 acceptance decision

The frozen O1 baseline contains 30 human labels: 16 `PASS` and 14 `FAIL`. O1-023 is `FAIL`: `Keyboard Shortcuts` is too narrow; the accepted theme must express a broader reusable interaction capability.

O1 evaluates theme, sentiment, urgency, and summary together. Priority remains outside O1 because Python deterministically maps urgency to priority.

The V1 owner accepted the combined O1 evaluator without an additional blind calibration run. This is a deliberate scope decision, not a measured calibration result. No agreement, TPR, TNR, or judge-acceptance percentage is claimed for the combined O1 evaluator.

## Historical record

The earlier V1.1 theme-only judge produced 86.7% agreement (26/30) against the prior review state, with disagreements on O1-004, O1-006, O1-019, and O1-023. It is retained only as historical context; it does not calibrate the broader combined O1 evaluator.

## Preserved source artifacts

The repository preserves the original V1 generation artifacts unchanged:

- `evals/results/o1-v1-outputs.jsonl`
- `evals/run_o1_v1.py`
- `evals/llm_judge.py`

At finalization time, the local repository did not contain separate V1.0 or V1.1 judge prompt files or raw per-case judge-result files. They were not recreated from memory or aggregate metrics.

## Revisit trigger

Run formal O1 calibration if the evaluator becomes a release gate, automated scoring is used to make a decision without human review, or future V2 results need a measured judge-quality comparison.
