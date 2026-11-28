# O1 Judge Calibration Log

## Final status

LLM Judge V1.1 is frozen and accepted for V1 evaluation with known limitations. No V1.2 calibration round is planned.

| Metric | V1.0 | V1.1 final | Target |
| --- | ---: | ---: | ---: |
| Human–judge agreement | 80% (24/30) | 90% (27/30) | at least 90% |
| True-positive rate | 73.3% | 87.5% | at least 90% |
| True-negative rate | 86.7% | 92.9% | at least 95% |
| Disagreements | 6 | 3 | at most 3 |
| Decision | Not accepted | Accepted with limitations | Accepted |

V1.1 meets the overall agreement and disagreement-count thresholds. Its true-positive and true-negative rates remain below their individual targets, so the acceptance is explicitly limited rather than unconditional.

## Final human-review decision

O1-023 changed from `FAIL` to `PASS`. `Keyboard Shortcuts` is a valid reusable interaction capability for the supplied feedback.

This changes the finalized human baseline from 15 pass / 15 fail to 16 pass / 14 fail.

## Remaining disagreements

| Test ID | Human | Judge V1.1 | Accepted interpretation |
| --- | --- | --- | --- |
| O1-004 | PASS | FAIL | A related performance and usability observation may share a theme when both experiences remain represented. |
| O1-006 | FAIL | PASS | The feedback is ambiguous and does not establish product quality or customer experience; prefer a general or uncertain interpretation. |
| O1-019 | PASS | FAIL | Password reset is an acceptable capability-level theme for the feedback. |

These are documented limitations, not a request for another prompt-tuning round.

## Artifact preservation note

The repository currently preserves the existing V1 generation artifacts unchanged:

- `evals/results/o1-v1-outputs.jsonl`
- `evals/run_o1_v1.py`
- `evals/llm_judge.py`

At finalization time, the local repository did not contain separate V1.0 or V1.1 judge prompt files or raw per-case judge-result files. They were not recreated from memory or aggregate metrics. Add those source artifacts later only from their original, verifiable content.

## Closure

- O1 human review: complete
- Judge V1.0 calibration: preserved as the baseline metrics above
- Judge V1.1 calibration: complete and frozen
- V1.2: not planned
- Next phase: trace analysis and failure classification
