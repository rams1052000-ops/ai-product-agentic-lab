# Evaluation Roadmap

## V1 evaluation decision

The frozen O1 baseline contains 30 human labels: 16 `PASS` and 14 `FAIL`. O1-023 is `FAIL` because its theme must be broader semantically. O1 evaluates theme, sentiment, urgency, and summary together. Priority is evaluated deterministically by O3.

The V1 owner accepted the combined O1 evaluator without an additional blind calibration run. G2/G3 manual validation was also waived based on review of the implementation and passing deterministic tests. These are scope decisions, not additional measured results.

## Completed

- [x] Build and execute the frozen 30-case Qwen V1 dataset
- [x] Complete human review for all 30 outputs
- [x] Complete 30-case trace analysis and failure classification
- [x] Implement combined O1 and O3 evaluators
- [x] Map T1–T3, G2–G3, and X2 to deterministic tests and capability inspection
- [x] Pass the deterministic and evaluator-contract suite: 35 tests
- [x] Accept V1 evaluation scope without additional O1 calibration or G2/G3 manual execution

## Next

- [ ] Use the trace findings to scope V2 implementation
- [ ] Rerun the frozen evaluator suite against V2
- [ ] Calibrate O1 if it becomes a release gate or automated decision-maker

## Deferred optional evaluators

G1 grounding and X1 usefulness are implemented but are not V1 release gates. Revisit them when a separate grounding or Product Manager usability signal is needed.
