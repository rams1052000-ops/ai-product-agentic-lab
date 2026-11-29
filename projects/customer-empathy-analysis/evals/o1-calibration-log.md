# O1 Judge Calibration Log

## Current status

The human baseline is complete: 30 O1 cases with 16 `PASS` and 14 `FAIL` labels. O1-023 is `FAIL`: `Keyboard Shortcuts` is too narrow; the accepted theme must express the broader reusable interaction capability.

O1 now evaluates the complete Qwen semantic analysis: theme, sentiment, urgency, and summary. Priority remains outside O1 because Python deterministically maps urgency to priority.

## Calibration status

The previous V1.1 judge was calibrated only for theme extraction. Its historic theme-only result was 86.7% agreement (26/30), with four disagreements: O1-004, O1-006, O1-019, and O1-023.

That judge is superseded by the combined O1 evaluator. No agreement, TPR, TNR, or acceptance result is claimed for the combined O1 evaluator until it is run blind against this frozen 30-label baseline and compared with the human labels.

## Preserved source artifacts

The repository preserves the original V1 generation artifacts unchanged:

- `evals/results/o1-v1-outputs.jsonl`
- `evals/run_o1_v1.py`
- `evals/llm_judge.py`

At finalization time, the local repository did not contain separate V1.0 or V1.1 judge prompt files or raw per-case judge-result files. They were not recreated from memory or aggregate metrics.

## Next calibration step

1. Run the combined O1 evaluator blind on the 30 frozen V1 outputs.
2. Compare its PASS/FAIL verdicts with the imported human labels.
3. Review disagreements and record agreement, TPR, TNR, and an explicit acceptance decision.
4. Do not create another judge version unless the evidence warrants it.
