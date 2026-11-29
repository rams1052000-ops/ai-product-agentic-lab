# Evaluation Roadmap

## Current decision

O1 judge calibration is closed. LLM Judge V1.1 is frozen at 90% human–judge agreement and accepted with documented limitations. Do not create V1.2 for the three remaining disagreements.

## Completed

- [x] O1 human evaluation
- [x] LLM Judge V1.0 blind evaluation
- [x] LLM Judge V1.1 prompt refinement and blind evaluation
- [x] Human review of V1.1 disagreements
- [x] O1-023 human label updated to `PASS`
- [x] Judge alignment measured: 90% agreement, 87.5% TPR, 92.9% TNR
- [x] V1.1 accepted with limitations and frozen
- [x] Remaining disagreements documented: O1-004, O1-006, O1-019
- [x] Complete trace analysis and failure classification for all 30 O1 cases
- [x] Implement O2 classification, O3 calculation, G1 grounding, and X1 usefulness evaluators
- [x] Map T1–T3, G2–G3, and X2 to deterministic tests and capability inspection
- [x] Pass the complete deterministic and evaluator-contract suite: 37 tests

## Next

- [ ] Create independent human labels for O2, G1, and X1
- [ ] Calibrate and explicitly accept or reject each new semantic judge
- [ ] Record the complete V1 evaluator baseline
- [ ] Use findings to inform V2 implementation
- [ ] Rerun the frozen evaluator suite against V2

## Recalibration trigger

Reopen judge calibration only if future evaluations reveal a material quality problem. Do not tune solely to eliminate the three accepted disagreements.
