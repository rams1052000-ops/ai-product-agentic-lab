# V1 Evaluator Coverage

This matrix separates evaluator implementation from calibration and product capability. An evaluator can be implemented even when the current MVP receives `FAIL` or `N/A`. Semantic judges are not considered calibrated until they are compared with human labels.

| Criterion | Evaluator | Method | Implementation | Calibration / baseline status |
| --- | --- | --- | --- | --- |
| O1 Meaningful themes | `o1_evaluator.py` | LLM judge + human labels | Complete | Judge V1.1 frozen at 90% agreement |
| O2 Sentiment, urgency, summary | `o2_evaluator.py` | LLM judge + human labels | Complete | Human labels and calibration required |
| O3 Priority and aggregate calculations | `o3_evaluator.py` + database tests | Deterministic Python | Complete | Deterministic; no judge calibration required |
| T1 Valid workflow and safe failure | Application tests | Deterministic Python | Complete | Baseline covered by tests |
| T2 Evidence-backed aggregated insights | Capability check | Code/trace inspection | Complete | `N/A` for V1: recommendations/insights are not implemented |
| T3 Correct responsibility boundaries | Application and tool tests | Deterministic Python + trace inspection | Complete | Baseline covered by tests |
| G1 Evidence grounding | `g1_evaluator.py` | LLM judge + human labels | Complete | Human labels and calibration required |
| G2 Data integrity and business rules | O3, database, validation tests | Deterministic Python | Complete | Baseline covered by tests |
| G3 Human oversight and restricted actions | Allowlist and scope tests | Deterministic Python + trace inspection | Complete | Local MVP has one bounded tool and no autonomous external actions |
| X1 Understandable, useful analysis | `x1_evaluator.py` | LLM judge + human labels | Complete | Human labels and calibration required |
| X2 Safe and actionable recovery | Application tests + human UI review | Deterministic Python + human | Complete | Deterministic behavior covered; human wording review required |

## Deterministic evidence

The automated test suite verifies:

- required input and approved source validation;
- no persistence after invalid input or analysis failure;
- JSON retry and terminal failure behavior;
- required analysis fields and allowed sentiment/urgency values;
- exactly one allowlisted priority tool request with unchanged urgency;
- deterministic High/P1, Medium/P2, and Low/P3 mapping;
- parameterized persistence, filters, sorting, and aggregate counts;
- evaluator input and output contracts.

## Semantic calibration work still requiring a human

O2, G1, and X1 must each follow the same process used for O1:

1. Select a representative labeled sample from frozen outputs.
2. Record human PASS/FAIL labels without seeing judge verdicts.
3. Run the focused judge.
4. Compare agreement, true-positive rate, true-negative rate, and disagreements.
5. Resolve ambiguous rubric or human-label decisions.
6. Freeze the judge only after an explicit acceptance decision.

Do not reuse O1's 90% calibration score for these evaluators. Each semantic criterion requires its own calibration.

## V1 capability boundaries

T2 is intentionally `N/A` because V1 displays deterministic counts but does not generate aggregated insights or recommendations. Theme normalization, multi-theme storage, recommendations, and approval workflows remain proposed V2 capabilities. Evaluators must not report those capabilities as implemented.
