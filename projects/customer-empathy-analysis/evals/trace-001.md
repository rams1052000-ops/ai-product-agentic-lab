# O1 V1 Trace Analysis — 30 Cases

**Status:** Complete analysis of the frozen O1 V1 run
**Scope:** Production Qwen output and application boundary; judge calibration is out of scope
**Run:** `qwen3.5:latest`, prompt hash `e9cfc2734cf5`, generated 2026-11-23
**Evidence:** `results/o1-v1-outputs.jsonl`, `results/o1-v1-human-review.csv`, finalized human baseline, and `llm_service.py`

## Executive finding

The finalized human baseline contains **16 passes and 14 failures**. All 30 generations completed without a recorded generation error. The dominant failure is architectural: the production response contract accepts one `theme` string, while eight cases require multiple distinct experiences. The validator verifies shape and enum values but cannot detect missing, combined, or over-specific themes.

This analysis proposes changes; it does not modify the production prompt, validation, storage model, or application code.

## Trace path

Each recorded case follows this path:

1. `run_o1_v1.py` loads the fixed feedback and expected behavior.
2. `llm_service.py` sends the feedback and `SYSTEM_PROMPT` to local Qwen.
3. Qwen returns one theme plus sentiment, urgency, and summary.
4. `_validate_analysis` checks required fields, allowed enums, non-empty values, and length limits.
5. Qwen requests the deterministic priority tool; the application maps urgency to priority.
6. The runner records the final output in `results/o1-v1-outputs.jsonl`.
7. Human review evaluates whether all meaningful customer themes were preserved.

## Case-by-case analysis

| ID | Human | Qwen theme | Trace observation | Root cause | Proposed response |
| --- | --- | --- | --- | --- | --- |
| O1-001 | PASS | App functionality | Broad failure represented without inventing a feature. | None | Preserve behavior. |
| O1-002 | PASS | Payment processing failure | Checkout/payment failure represented directly. | None | Preserve behavior. |
| O1-003 | FAIL | Checkout Search Functionality | Negative checkout and positive search are collapsed into one ambiguous theme. | Single-theme schema; grouping instruction absent | Support multiple theme objects; prompt Qwen to separate unrelated experiences. |
| O1-004 | PASS | App Performance | Theme is broad, while the summary retains both speed and ease of use; accepted after human review. | Accepted abstraction | Preserve as an allowed broad grouping; monitor usability loss. |
| O1-005 | PASS | App Usage | Neutral activity is represented without an invented problem or benefit. | None | Preserve behavior. |
| O1-006 | FAIL | Product Quality | Vague dissatisfaction is converted into an unsupported conclusion about product quality. | Ambiguity guidance too weak | Add an explicit vague-feedback example and prefer General Feedback/General Experience when no cause is stated. |
| O1-007 | PASS | App Experience | Strong dissatisfaction is preserved without inventing a defect. | None | Preserve behavior. |
| O1-008 | PASS | Data Loss | Critical data-loss meaning is represented directly. | None | Preserve behavior. |
| O1-009 | PASS | Performance Issues | Login slowness and checkout crashing are accepted as related reliability/performance problems. | Accepted grouping | Preserve behavior. |
| O1-010 | FAIL | Page Load Speed | Evidence is correct, but the label is symptom-specific rather than a reusable capability-level theme. | No abstraction/taxonomy rule | Add capability-level naming guidance or normalize to App Performance after generation. |
| O1-011 | PASS | Performance Issues | Both loading delays are represented by an accurate broader theme. | None | Preserve behavior. |
| O1-012 | FAIL | Invoice Total Error | Positive documentation experience is present in the summary but missing from the theme. | Single-theme schema; completeness not validated | Support multiple theme objects: Billing Accuracy and Product Documentation. |
| O1-013 | FAIL | Notification Latency | Positive dark-mode/design experience is omitted from the theme. | Single-theme schema; completeness not validated | Support multiple theme objects: Notification Performance and Visual Design. |
| O1-014 | FAIL | PDF Export Functionality | Meaning is correct, but the theme is unnecessarily format-specific for reuse. | No abstraction/taxonomy rule | Normalize to Export Functionality; retain PDF evidence in the summary. |
| O1-015 | PASS | Streaming Performance Issues | Audio and video problems are accurately grouped as related media playback failures. | None | Preserve behavior. |
| O1-016 | FAIL | App stability and billing accuracy | The theme combines two problems and omits the positive support experience. | Single-theme schema; completeness not validated | Support separate App Stability, Billing Accuracy, and Customer Support themes. |
| O1-017 | PASS | Onboarding Experience | Broad theme plus mixed summary preserves confusing instructions and helpful tooltips. | Accepted grouping | Preserve behavior. |
| O1-018 | FAIL | Desktop Layout Issues | Positive mobile navigation is only in the summary and absent from the theme. | Single-theme schema; completeness not validated | Support separate Mobile Usability and Desktop Usability themes. |
| O1-019 | PASS | Password Reset Link Expiration | Specific label still represents the account-recovery capability and linked timing failure; accepted after human review. | Accepted abstraction | Preserve as valid; optionally normalize to Account Recovery only if taxonomy requires it. |
| O1-020 | PASS | Search functionality | Search relevance and filtering are accepted as related discovery problems. | None | Preserve behavior. |
| O1-021 | FAIL | Pricing clarity | Positive application performance is present in the summary but missing from the theme. | Single-theme schema; completeness not validated | Support separate Pricing Clarity and App Performance themes. |
| O1-022 | PASS | App Satisfaction | Broad positive sentiment is represented without an invented benefit. | None | Preserve behavior. |
| O1-023 | PASS | Keyboard Shortcuts | Valid reusable interaction capability; human label finalized as PASS. | None | Preserve behavior. |
| O1-024 | FAIL | App Performance and Ads | Unrelated advertising and battery-consumption experiences are collapsed together. | Single-theme schema; grouping instruction absent | Support separate Advertising Experience and App Resource Consumption themes. |
| O1-025 | PASS | File upload format support | JPG failure and PNG success remain distinguishable within one upload capability. | None | Preserve behavior. |
| O1-026 | FAIL | Customer Support Response Time | Label captures delay but omits the unresolved outcome; the summary contains both. | Theme completeness/abstraction gap | Prefer Customer Support Quality or emit response-time and resolution themes separately. |
| O1-027 | FAIL | Calculator App Permissions | Privacy evidence is present, but the label is application-specific rather than reusable. | No abstraction/taxonomy rule | Normalize to App Permissions and Data Privacy. |
| O1-028 | FAIL | Calendar Synchronization | Theme names the capability but does not distinguish a requested feature from an existing capability or defect. | Intent is absent from output contract | Add intent/type such as `Feature Request`, or encode it in a controlled theme label. |
| O1-029 | PASS | Accessibility and Visual Design | Contrast and screen-reader labeling are both supported under accessibility. | None | Preserve behavior. |
| O1-030 | FAIL | Filter persistence and export | Dashboard design is omitted and unrelated filter/export experiences are combined. | Single-theme schema; completeness not validated | Support separate Filter Persistence, Export Functionality, and Dashboard Design themes. |

## Failure clusters

| Cluster | Cases | Count | Primary remedy |
| --- | --- | ---: | --- |
| Multiple distinct experiences cannot be represented safely | 003, 012, 013, 016, 018, 021, 024, 030 | 8 | Change output contract and storage from one theme string to multiple theme objects. |
| Theme abstraction/taxonomy inconsistency | 010, 014, 027 | 3 | Add naming guidance plus controlled normalization. |
| Unsupported inference from ambiguous feedback | 006 | 1 | Add prompt rule and example for vague feedback. |
| Theme omits a material aspect of one experience | 026 | 1 | Add completeness guidance; prefer capability-level support quality. |
| Feature-request intent is not represented | 028 | 1 | Add an intent/type field or controlled feature-request convention. |

## Recommended implementation sequence

1. **Change the contract first:** replace `theme: string` with `themes: array` of structured theme objects. Each object should carry at least a reusable theme name and the sentiment for that experience.
2. **Update persistence and presentation:** store and display multiple themes without collapsing them. Preserve the original feedback as evidence.
3. **Refine the Qwen production prompt:** require all distinct experiences, allow related grouping only when meaning is preserved, handle vague feedback conservatively, and distinguish feature requests.
4. **Add normalization:** map overly specific labels to approved capability-level themes while retaining specifics in evidence or summaries.
5. **Strengthen validation:** validate the new structure and allowed values. Deterministic validation can enforce shape but should not pretend to prove semantic completeness.
6. **Rerun the frozen 30 cases:** compare against the same human baseline. Do not edit expected labels to make the new version pass.

## Decision boundary

The trace evidence supports changes to the production Qwen contract, prompt, persistence, and validation. It does **not** support more judge tuning. Judge V1.1 remains frozen and its three accepted disagreements remain documented in `o1-calibration-log.md`.
