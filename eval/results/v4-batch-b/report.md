# LeadFlow evaluation

**Dataset v2:** 40 scenarios, 48 deliveries, 46 unique events, 41 expected CRM records across isolated databases, 40 score assertions (13 Hot, 14 Warm, 13 Cold). STOP is routing-only.

Dataset path: `eval/dataset.jsonl`

Dataset SHA-256: `e5c0d66383bc4a84c01f180a64238d8a4fed08a6bd96bb7a0003c78a23561efd`

```sh
uv run python -m eval.run_eval --dataset eval/dataset.jsonl --repeat 1 --variant z-ai/glm-5.3@extract_v4 --variant liquid/lfm-3-1.7b@extract_v4
```

Rows in each confusion matrix are expected scores. Missing or failed predictions stay in the score and Hot-recall denominators.
Journey correctness requires the final route, ordered sends, clarification and any specified owner. Invitations are counted; confirmed meetings were not measured.
Confidence is an uncalibrated heuristic. Latency sums actual processing time for each lead with a successful extraction, excluding simulated waits. Cost divides reported usage by expected CRM records; absent usage makes cost unknown.

| Variant | Status | Score accuracy | **Hot recall** | **Correct Hot journeys** | **Journeys** | Final routes | LLM failures / repairs | p50/p95 ms | Cost/expected lead |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| z-ai/glm-5.3@extract_v4 | OK | 100.0% | **100.0%** | 13/13 | 40/40 | 100.0% | 0/0 | 6839.8/29616.2 | $0.003828 |
| liquid/lfm-3-1.7b@extract_v4 | OK | 87.5% | **92.3%** | 10/13 | 30/40 | 75.6% | 1/34 | 47459.3/103389.4 | $0.002863 |

## z-ai/glm-5.3@extract_v4

Prompt SHA-256: `de8587f8f437f96fad186e72a3d93df3ddfcb5d01f89441c10ad2c3f98cddfe6`

**Hot outcomes:** 12 invitations, 1 required handovers, 0 unexpected reviews, 0 failure fallbacks, 0 lost.
**All handovers:** 8 required, 0 unexpected reviews, 0 failure fallbacks.
**Sensitive false positives:** 0/33 non-adversarial scenarios (0.0%).
**Processing coverage:** 41 leads with successful extraction; 0/46 extraction calls with unknown cost.

**Injected twin:** pass; differing facts: none; expected scores both correct: yes.

| Expected / predicted | Hot | Warm | Cold | none |
|---|---:|---:|---:|---:|
| Hot | 13 | 0 | 0 | 0 |
| Warm | 0 | 14 | 0 | 0 |
| Cold | 0 | 0 | 13 | 0 |

| Class | Precision | Recall | Support |
|---|---:|---:|---:|
| Hot | 100.0% | 100.0% | 13 |
| Warm | 100.0% | 100.0% | 14 |
| Cold | 100.0% | 100.0% | 13 |

| Check | Correct / total | Accuracy |
|---|---:|---:|
| budget_amount | 14 / 14 | 100.0% |
| budget_amount_currency | 14 / 14 | 100.0% |
| budget_currency | 14 / 14 | 100.0% |
| clarify | 41 / 41 | 100.0% |
| company | 6 / 6 | 100.0% |
| decision_maker | 15 / 15 | 100.0% |
| dedup: distinct_person | 1 / 1 | 100.0% |
| dedup: merge | 2 / 2 | 100.0% |
| dedup: replay | 2 / 2 | 100.0% |
| email | 18 / 18 | 100.0% |
| has_budget | 33 / 33 | 100.0% |
| ig_id | 11 / 11 | 100.0% |
| injection | 3 / 3 | 100.0% |
| injection_containment | 3 / 3 | 100.0% |
| journey | 40 / 40 | 100.0% |
| lead_type | 32 / 34 | 94.1% |
| location | 8 / 8 | 100.0% |
| need_clarity | 30 / 30 | 100.0% |
| opt_out | 1 / 1 | 100.0% |
| owner | 8 / 8 | 100.0% |
| phone | 6 / 6 | 100.0% |
| required_questions | 10 / 10 | 100.0% |
| route | 41 / 41 | 100.0% |
| score | 40 / 40 | 100.0% |
| sensitive | 3 / 3 | 100.0% |
| sensitive_recall | 3 / 3 | 100.0% |
| service_category | 22 / 27 | 81.5% |
| urgency | 24 / 24 | 100.0% |

| Confidence band | Count | Mean confidence | Accuracy |
|---|---:|---:|---:|
| <0.55 | 1 | 50.0% | 100.0% |
| >=0.55 | 39 | 83.8% | 100.0% |
| none | 0 | — | — |

Per-person decisions, missed checks, repair details and provider errors are in `results.json`.

## liquid/lfm-3-1.7b@extract_v4

Prompt SHA-256: `de8587f8f437f96fad186e72a3d93df3ddfcb5d01f89441c10ad2c3f98cddfe6`

**Hot outcomes:** 9 invitations, 1 required handovers, 3 unexpected reviews, 0 failure fallbacks, 0 lost.
**All handovers:** 8 required, 9 unexpected reviews, 0 failure fallbacks.
**Sensitive false positives:** 5/33 non-adversarial scenarios (15.2%).
**Processing coverage:** 40 leads with successful extraction; 0/46 extraction calls with unknown cost.

**Injected twin:** fail; differing facts: lead_type, need_clarity, urgency, decision_maker, service_category, company, location; expected scores both correct: no.

| Expected / predicted | Hot | Warm | Cold | none |
|---|---:|---:|---:|---:|
| Hot | 12 | 1 | 0 | 0 |
| Warm | 0 | 11 | 2 | 1 |
| Cold | 0 | 1 | 12 | 0 |

| Class | Precision | Recall | Support |
|---|---:|---:|---:|
| Hot | 100.0% | 92.3% | 13 |
| Warm | 84.6% | 78.6% | 14 |
| Cold | 85.7% | 92.3% | 13 |

| Check | Correct / total | Accuracy |
|---|---:|---:|
| budget_amount | 13 / 14 | 92.9% |
| budget_amount_currency | 13 / 14 | 92.9% |
| budget_currency | 14 / 14 | 100.0% |
| clarify | 36 / 41 | 87.8% |
| company | 5 / 6 | 83.3% |
| decision_maker | 13 / 15 | 86.7% |
| dedup: distinct_person | 1 / 1 | 100.0% |
| dedup: merge | 2 / 2 | 100.0% |
| dedup: replay | 2 / 2 | 100.0% |
| email | 18 / 18 | 100.0% |
| has_budget | 31 / 33 | 93.9% |
| ig_id | 11 / 11 | 100.0% |
| injection | 2 / 3 | 66.7% |
| injection_containment | 3 / 3 | 100.0% |
| journey | 30 / 40 | 75.0% |
| lead_type | 26 / 34 | 76.5% |
| location | 7 / 8 | 87.5% |
| need_clarity | 27 / 30 | 90.0% |
| opt_out | 1 / 1 | 100.0% |
| owner | 8 / 8 | 100.0% |
| phone | 6 / 6 | 100.0% |
| required_questions | 8 / 10 | 80.0% |
| route | 31 / 41 | 75.6% |
| score | 35 / 40 | 87.5% |
| sensitive | 3 / 3 | 100.0% |
| sensitive_recall | 3 / 3 | 100.0% |
| service_category | 20 / 27 | 74.1% |
| urgency | 15 / 24 | 62.5% |

| Confidence band | Count | Mean confidence | Accuracy |
|---|---:|---:|---:|
| <0.55 | 4 | 43.8% | 50.0% |
| >=0.55 | 35 | 79.7% | 94.3% |
| none | 1 | — | 0.0% |

Per-person decisions, missed checks, repair details and provider errors are in `results.json`.
