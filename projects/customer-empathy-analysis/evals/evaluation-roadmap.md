# Evaluation Roadmap

## Current decision

The frozen O1 baseline contains 30 human labels: 16 `PASS` and 14 `FAIL`. O1-023 is `FAIL` because its theme must be broader semantically. O1 now evaluates theme, sentiment, urgency, and summary together. Priority is evaluated deterministically by O3.

## Completed

- [x] Build and execute the frozen 30-case Qwen V1 dataset
- [x] Complete human review for all 30 outputs
- [x] Complete 30-case trace analysis and failure classification
- [x] Implement combined O1, O3, G1, and X1 evaluators
- [x] Map T1–T3, G2–G3, and X2 to deterministic tests and capability inspection
- [x] Pass the deterministic and evaluator-contract suite: 35 tests

## Next

- [ ] Run and calibrate the combined O1 judge against the frozen human baseline
- [ ] Calibrate G1 and X1 only if they are needed as separate release signals
- [ ] Record the complete V1 evaluator baseline
- [ ] Use findings to scope V2 implementation
- [ ] Rerun the frozen evaluator suite against V2

## Recalibration trigger

Revise a judge only when blind-run evidence and reviewed disagreements warrant it. Do not tune solely to eliminate known cases.
