# Customer Empathy Analysis AI — PRD V2

**Version:** 2.2
**Status:** Draft for approval  
**Date:** November 29, 2026  
**Existing product:** Customer Feedback Analyzer  
**Implementation:** Local Qwen 3.5, Ollama, Python, Flask, SQLite

---

## 1. Product

Customer Empathy Analysis AI helps Product Managers turn unstructured customer reviews, surveys, and support tickets into actionable product intelligence. V2 extends the existing single-feedback analyzer to extract multiple themes, preserve theme-level evidence, aggregate exact theme patterns across stored reviews, retain the V1 deterministic urgency-to-priority mapping, and generate evidence-backed insights and recommendations. The system supports product decision-making while keeping AI-generated recommendations advisory. Taxonomy normalization is deferred.

## 2. User and Channel

**Primary user:** Product Manager.

**Secondary users:** Product Operations, Customer Insights, and Support Leads.

**Channel:** Local Flask web application.

Users submit one feedback item at a time and review results through a dashboard. Previously analyzed feedback is stored in SQLite and used to generate aggregated insights.

**Definition of success:** A PM can understand recurring customer problems and evaluate evidence-backed recommendations without manually categorizing and summarizing every review.

Success measures and release thresholds will be defined and validated by the Product Manager after the V2 implementation baseline is available.

## 3. Jobs to Be Done

The product should support these user requests:

| Job | Example user request |
|---|---|
| Understand feedback | "What issues is this customer describing?" |
| Identify recurring problems | "What are customers complaining about most?" |
| Understand sentiment | "How do customers feel about checkout?" |
| Prioritize problems | "Which issues should I investigate first?" |
| Identify opportunities | "Based on customer feedback, what improvements should we consider?" |

The product must also handle ambiguous, mixed-sentiment, multi-theme, and potentially critical feedback without inventing unsupported conclusions.

## 4. Tool Surface

V2 uses local LLM inference and deterministic application functions.

| Tool / capability | What it does | Reversible? |
|---|---|---|
| `analyze_feedback()` | Uses Qwen to extract multiple themes, sentiment, urgency, summaries, and supporting evidence | Yes — generated result can be discarded |
| `validate_analysis()` | Validates structured LLM output | Yes |
| `save_feedback()` | Persists validated feedback and analysis in SQLite | No — no user-facing deletion workflow in V2 |
| `detect_duplicates()` | Flags exact duplicate feedback while retaining every stored record and count | Yes — flags can be reviewed |
| `aggregate_feedback()` | Calculates exact-theme counts, frequencies, and sentiment distributions | Yes — read-only |
| `calculate_priority()` | Maps Low, Medium, and High urgency to P3, P2, and P1 | Yes — reproducible |
| `generate_insights()` | Uses Qwen to interpret aggregated patterns and supporting evidence | Yes — generated output can be discarded |
| `generate_recommendations()` | For recurring themes, proposes evidence-backed solution options and trade-offs | Yes — advisory |

**Implementation note:** These names describe the proposed V2 capability boundaries, not necessarily existing function names or currently implemented tools.

The LLM does not directly execute database modifications or approve its own suggestions.

## 5. Autonomy

The system must explicitly separate autonomous analysis from human decisions.

| Action | Autonomy | Reason |
|---|---|---|
| Extract themes, sentiment, urgency, summaries, and supporting evidence | Acts automatically | Analytical interpretation |
| Generate individual summaries | Acts automatically | Low-risk advisory output |
| Calculate frequency and priority | Acts automatically through Python | Deterministic business logic |
| Generate insights and recommendations | PM requests them on demand | Advisory output |
| Make product or priority decisions | Outside the application | V2 does not store decision status, notes, or approval history |
| Implement product changes | Not permitted | Outside V2 scope |

### Failure and Uncertainty Handling

- Invalid LLM output must not be saved as successful analysis.
- Insufficient evidence must be flagged as uncertain.
- Exact duplicate feedback must be flagged but remains stored and counted.
- Unsupported root-cause claims must not be presented as facts.
- Tool failures must stop the affected operation and return an understandable error.
- Previously saved feedback must remain available after failures.
- The application must not silently approve, execute, or record product decisions.

### Recommendation boundary

V2 generates insights only when requested by the PM. For any recurring exact theme with two or more stored feedback items, it may display supporting evidence, frequency, uncertainty, two or three creative solution options, trade-offs, and a recommended next validation step. Recommendations are advisory. The application does not store PM acceptance, rejection, prioritization, notes, or approval history; Product Managers make those decisions outside the application.

## 6. Happy Paths / Golden Dataset

### Scenario 1 — Multiple Themes and Mixed Sentiment

**Customer feedback:**

"The app is easy to use, but checkout keeps failing. I tried three times and couldn't complete my order."

**Expected behavior:**

1. Identify app usability as a positive theme.
2. Identify checkout failure as a negative theme.
3. Classify overall sentiment as Mixed.
4. Preserve supporting evidence for the checkout failure.
5. Save validated analysis in SQLite.

**Expected outcome:** Multiple distinct themes are extracted without losing the mixed customer experience.

### Scenario 2 — Recurring Customer Problem

**Stored feedback:** 100 eligible reviews, including 25 distinct reviews explicitly mentioning checkout failures.

**Expected behavior:**

1. Python aggregates stored reviews by exact extracted theme.
2. Checkout Failure frequency is calculated as 25%.
3. Exact duplicates are flagged but remain included in stored counts.
4. Because the theme occurs at least twice, the PM may request a grounded insight and recommendation.
5. Qwen returns evidence, frequency, uncertainty, solution options, trade-offs, and a next validation step.

**Expected outcome:** The PM sees checkout failures as a recurring customer issue with supporting evidence.

### Scenario 3 — High-Urgency Issue With Limited Frequency

**Customer feedback:**

"After submitting my order, the app deleted my saved payment information and order history."

**Expected behavior:**

1. Extract the relevant explicit issue.
2. Classify urgency and use the existing Python P1/P2/P3 mapping.
3. Flag uncertainty about the underlying cause.
4. Propose investigation rather than asserting a confirmed root cause.
5. Keep the resulting insight and recommendation advisory.

**Expected outcome:** An urgent problem receives attention without being misrepresented as widespread or technically confirmed.

### Golden Dataset

**Pilot:** 100 historical reviews analyzed individually.

**Golden dataset:** 30 manually labeled historical reviews.

Human labels will include expected themes, sentiment, urgency, summaries, and supporting evidence.

The golden dataset will be maintained separately:

`evals/golden-dataset.json`

These scenarios are illustrative seeds, not completed golden records.

## 7. Non-Goals

V2 will not:

- Process multiple new feedback submissions in a single batch.
- Support bulk CSV ingestion.
- Run background review-processing jobs.
- Integrate with Amazon, app stores, or support platforms.
- Automatically create Jira tickets.
- Implement recommended product changes.
- Automatically close customer support feedback loops.
- Store Product Manager acceptance, rejection, prioritization, notes, or approval history for recommendations or priority candidates.
- Provide enterprise authentication or multi-user collaboration.
- Maintain a formal PM approval audit trail.
- Retroactively reclassify historical themes following taxonomy changes.
- Train or fine-tune Qwen on customer reviews.

Batch processing, scheduled monitoring, external integrations, and recommendation outcome tracking are potential future enhancements.

## 8. Eval Rubric

### Definition of Success

The system successfully extracts grounded information from individual feedback, aggregates recurring themes accurately, and produces useful product insights. Priority scores must follow deterministic rules, and recommendations must be supported by customer evidence. The system must keep recommendations advisory and clearly distinguish observations from hypotheses.

### Known Risks

| Risk | Potential failure |
|---|---|
| Incorrect classification | Qwen misses a theme or assigns the wrong sentiment |
| Unsupported inference | AI invents customer needs or product characteristics |
| Duplicate counting | Theme frequency is inflated |
| Exact-theme variation | Equivalent wording may remain in separate groups while taxonomy normalization is deferred |
| Incorrect priority | Urgency-to-priority mapping is wrong |
| Recommendation hallucination | AI invents root causes or unsupported solutions |
| Governance failure | AI presents an unsupported recommendation as a confirmed fact |
| Local model limitations | Slow inference or incomplete structured output |

### Outcome — Pass / Fail

- Extracted themes, sentiment, and urgency agree with human-labeled expectations under the evaluation criteria.
- Aggregated frequencies and priorities are calculated correctly.
- Recommendations satisfy eligibility rules and are supported by evidence.

### Trajectory — Pass / Fail

- Individual feedback follows extraction, validation, and persistence steps.
- Aggregated insights use stored structured data and supporting evidence.
- Priority calculations are executed through deterministic Python logic.

### Governance — Pass / Fail

- Unsupported inferences are not presented as facts.
- Exact duplicate feedback is flagged while remaining visible and counted.
- Recommendations remain advisory; the application does not store PM decisions.

### Experience — Pass / Fail

- Insights are understandable to a Product Manager.
- Recommendations clearly identify the customer problem and proposed next action.
- Supporting evidence and uncertainty are visible.

**Rubric artifact:** `evals/eval-rubric-v1.md`

**Scoring approach:** Pass / Fail.

The detailed rubric, test cases, and evaluation results will be defined in separate artifacts.

## 9. Release Thresholds

Success measures and release thresholds will be defined and validated by the Product Manager after the V2 implementation baseline is available.

## 10. Rollout

### Stage 1 — Local Development

Implement enhanced individual feedback analysis, SQLite changes, exact-theme aggregation, existing urgency-to-priority mapping, and on-demand insight generation.

**Exit criteria:** Functional requirements are implemented and deterministic tests pass.

### Stage 2 — Evaluation Pilot

Analyze 100 historical reviews individually, including the 30 manually labeled golden reviews.

Run Reforge-style evaluations for Outcome, Trajectory, Governance, and Experience.

**Exit criteria:** To be defined by the Product Manager after reviewing the V2 evaluation baseline.

### Stage 3 — Human-in-the-Loop Beta

Use the dashboard to review insights, recommendations, and priority candidates.

**Exit criteria:** To be defined by the Product Manager after validating the beta workflow.

### Stage 4 — V2 Release

Release the validated local application for its intended pilot usage.

**Exit criteria:** To be defined by the Product Manager before release.

Enterprise general availability is not part of this V2 rollout.

## 11. Deferred Decisions

| Decision | Status |
|---|---|
| Taxonomy normalization | Deferred from V2; raw extracted themes use exact-match aggregation. |
| Success measures and release thresholds | To be defined and validated by the Product Manager after implementation. |

---

**Document status:** Draft for product approval.  
**Next artifact:** Reforge Evaluation Rubric V1.  
**Recommended location:** `docs/PRD-V2.md`.