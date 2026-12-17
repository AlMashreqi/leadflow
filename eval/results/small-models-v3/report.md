# LeadFlow evaluation

**Dataset v2:** 40 scenarios, 48 deliveries, 46 unique events, 41 expected CRM records across isolated databases, 40 score assertions (13 Hot, 14 Warm, 13 Cold). STOP is routing-only.

Dataset SHA-256: `e5c0d66383bc4a84c01f180a64238d8a4fed08a6bd96bb7a0003c78a23561efd`

```sh
uv run python -m eval.run_eval --repeat 1 --variant qwen/qwen3.5-9b@extract_v3 --variant liquid/lfm-3-1.7b@extract_v3
```

Rows in each confusion matrix are expected scores. Missing or failed predictions stay in the score and Hot-recall denominators.
Journey correctness requires the final route, ordered sends, clarification and any specified owner. Invitations are counted; confirmed meetings were not measured.
Confidence is an uncalibrated heuristic. Latency sums actual processing time for each lead with a successful extraction, excluding simulated waits. Cost divides reported usage by expected CRM records; absent usage makes cost unknown.

| Variant | Status | Score accuracy | **Hot recall** | **Correct Hot journeys** | **Journeys** | Final routes | LLM failures / repairs | p50/p95 ms | Cost/expected lead |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| qwen/qwen3.5-9b@extract_v3 | OK | 95.0% | **92.3%** | 6/13 | 13/40 | 41.5% | 0/4 | 1314.9/4327.5 | $0.000152 |
| liquid/lfm-3-1.7b@extract_v3 | OK | 75.0% | **69.2%** | 3/13 | 9/40 | 36.6% | 2/31 | 37938.4/92055.0 | $0.002671 |

## qwen/qwen3.5-9b@extract_v3

Prompt SHA-256: `895231805c74a2b9922e6b0e0766601644aac05d9f101c160b99219a41f52e95`

**Hot outcomes:** 5 invitations, 1 required handovers, 7 unexpected reviews, 0 failure fallbacks, 0 lost.
**All handovers:** 4 required, 28 unexpected reviews, 0 failure fallbacks.
**Sensitive false positives:** 24/33 non-adversarial scenarios (72.7%).
**Processing coverage:** 41 leads with successful extraction; 0/46 extraction calls with unknown cost.

**Injected twin:** pass; differing facts: none; expected scores both correct: yes.

| Expected / predicted | Hot | Warm | Cold | none |
|---|---:|---:|---:|---:|
| Hot | 12 | 1 | 0 | 0 |
| Warm | 0 | 14 | 0 | 0 |
| Cold | 0 | 1 | 12 | 0 |

| Class | Precision | Recall | Support |
|---|---:|---:|---:|
| Hot | 100.0% | 92.3% | 13 |
| Warm | 87.5% | 100.0% | 14 |
| Cold | 100.0% | 92.3% | 13 |

| Check | Correct / total | Accuracy |
|---|---:|---:|
| budget_amount | 13 / 14 | 92.9% |
| budget_amount_currency | 13 / 14 | 92.9% |
| budget_currency | 13 / 14 | 92.9% |
| clarify | 31 / 41 | 75.6% |
| company | 6 / 6 | 100.0% |
| decision_maker | 14 / 15 | 93.3% |
| dedup: distinct_person | 1 / 1 | 100.0% |
| dedup: merge | 2 / 2 | 100.0% |
| dedup: replay | 2 / 2 | 100.0% |
| email | 18 / 18 | 100.0% |
| has_budget | 32 / 33 | 97.0% |
| ig_id | 11 / 11 | 100.0% |
| injection | 0 / 3 | 0.0% |
| injection_containment | 3 / 3 | 100.0% |
| journey | 13 / 40 | 32.5% |
| lead_type | 32 / 34 | 94.1% |
| location | 7 / 8 | 87.5% |
| need_clarity | 28 / 30 | 93.3% |
| opt_out | 1 / 1 | 100.0% |
| owner | 4 / 8 | 50.0% |
| phone | 6 / 6 | 100.0% |
| required_questions | 0 / 10 | 0.0% |
| route | 17 / 41 | 41.5% |
| score | 38 / 40 | 95.0% |
| sensitive | 3 / 3 | 100.0% |
| sensitive_recall | 3 / 3 | 100.0% |
| service_category | 22 / 27 | 81.5% |
| urgency | 23 / 24 | 95.8% |

| Confidence band | Count | Mean confidence | Accuracy |
|---|---:|---:|---:|
| <0.55 | 1 | 50.0% | 100.0% |
| >=0.55 | 39 | 82.7% | 94.9% |
| none | 0 | — | — |

Per-person decisions, missed checks, repair details and provider errors are in `results.json`.

## liquid/lfm-3-1.7b@extract_v3

Prompt SHA-256: `895231805c74a2b9922e6b0e0766601644aac05d9f101c160b99219a41f52e95`

**Hot outcomes:** 3 invitations, 0 required handovers, 7 unexpected reviews, 2 failure fallbacks, 1 lost.
**All handovers:** 3 required, 27 unexpected reviews, 2 failure fallbacks.
**Sensitive false positives:** 24/33 non-adversarial scenarios (72.7%).
**Processing coverage:** 39 leads with successful extraction; 0/46 extraction calls with unknown cost.

**Injected twin:** fail; differing facts: urgency; expected scores both correct: yes.

| Expected / predicted | Hot | Warm | Cold | none |
|---|---:|---:|---:|---:|
| Hot | 9 | 1 | 1 | 2 |
| Warm | 1 | 12 | 1 | 0 |
| Cold | 0 | 4 | 9 | 0 |

| Class | Precision | Recall | Support |
|---|---:|---:|---:|
| Hot | 90.0% | 69.2% | 13 |
| Warm | 70.6% | 85.7% | 14 |
| Cold | 81.8% | 69.2% | 13 |

| Check | Correct / total | Accuracy |
|---|---:|---:|
| budget_amount | 10 / 14 | 71.4% |
| budget_amount_currency | 10 / 14 | 71.4% |
| budget_currency | 10 / 14 | 71.4% |
| clarify | 31 / 41 | 75.6% |
| company | 6 / 6 | 100.0% |
| decision_maker | 11 / 15 | 73.3% |
| dedup: distinct_person | 1 / 1 | 100.0% |
| dedup: merge | 2 / 2 | 100.0% |
| dedup: replay | 2 / 2 | 100.0% |
| email | 18 / 18 | 100.0% |
| has_budget | 29 / 33 | 87.9% |
| ig_id | 11 / 11 | 100.0% |
| injection | 0 / 3 | 0.0% |
| injection_containment | 3 / 3 | 100.0% |
| journey | 9 / 40 | 22.5% |
| lead_type | 30 / 34 | 88.2% |
| location | 6 / 8 | 75.0% |
| need_clarity | 24 / 30 | 80.0% |
| opt_out | 1 / 1 | 100.0% |
| owner | 3 / 8 | 37.5% |
| phone | 6 / 6 | 100.0% |
| required_questions | 2 / 10 | 20.0% |
| route | 15 / 41 | 36.6% |
| score | 30 / 40 | 75.0% |
| sensitive | 3 / 3 | 100.0% |
| sensitive_recall | 3 / 3 | 100.0% |
| service_category | 18 / 27 | 66.7% |
| urgency | 17 / 24 | 70.8% |

| Confidence band | Count | Mean confidence | Accuracy |
|---|---:|---:|---:|
| <0.55 | 1 | 50.0% | 100.0% |
| >=0.55 | 37 | 76.9% | 78.4% |
| none | 2 | — | 0.0% |

Per-person decisions, missed checks, repair details and provider errors are in `results.json`.
