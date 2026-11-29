# V1 Evaluator Coverage

This matrix separates evaluator implementation from calibration and product capability. An evaluator can be implemented even when the current MVP receives `FAIL` or `N/A`. Semantic judges are not calibrated until compared with the frozen human baseline.

| Criterion | Evaluator | Method | Implementation | Calibration / baseline status |
| --- | --- | --- | --- | --- |
| O1 Complete semantic analysis: theme, sentiment, urgency, summary | `o1_evaluator.py` | LLM judge + 30 human labels | Complete | V1 accepted without a new blind calibration run; no combined-judge metrics claimed |
| O3 Priority and aggregate calculations | `o3_evaluator.py` + database tests | Deterministic Python | Complete | Deterministic; no judge calibration required |
| T1 Valid workflow and safe failure | Application tests | Deterministic Python | Complete | Baseline covered by tests |
| T2 Evidence-backed aggregated insights | Capability check | Code/trace inspection | Complete | `N/A` for V1: recommendations/insights are not implemented |
| T3 Correct responsibility boundaries | Application and tool tests | Deterministic Python + trace inspection | Complete | Baseline covered by tests |
| G1 Evidence grounding | `g1_evaluator.py` | LLM judge + human labels | Complete | Not a V1 release gate; calibrate only if separately needed |
| G2 Data integrity and business rules | O3, database, validation tests | Deterministic Python | Complete | Baseline covered by tests |
| G3 Human oversight and restricted actions | Allowlist and scope tests | Deterministic Python + trace inspection | Complete | Local MVP has one bounded tool and no autonomous external actions |
| X1 Understandable, useful analysis | `x1_evaluator.py` | LLM judge + human labels | Complete | Not a V1 release gate; calibrate only if separately needed |
| X2 Safe and actionable recovery | Application tests + human UI review | Deterministic Python + human | Complete | Deterministic behavior covered; human wording review required |

## Deterministic evidence

The automated test suite verifies required input and source validation, no persistence after invalid input or analysis failure, JSON retry and terminal failure behavior, required analysis fields and allowed sentiment/urgency values, priority-tool allowlisting, deterministic priority mapping, and database filters, sorting, and aggregate counts.

## V1 capability boundaries

T2 is `N/A` because V1 displays deterministic counts but does not generate aggregated insights or recommendations. Theme normalization, multi-theme storage, recommendations, and approval workflows remain proposed V2 capabilities. Evaluators must not report those capabilities as implemented.
