# LeadFlow evaluation

**Dataset v2:** 40 scenarios, 48 deliveries, 46 unique events, 41 expected CRM records across isolated databases, 40 score assertions (13 Hot, 14 Warm, 13 Cold). STOP is routing-only.

Dataset path: `eval/dataset.jsonl`

Dataset SHA-256: `e5c0d66383bc4a84c01f180a64238d8a4fed08a6bd96bb7a0003c78a23561efd`

```sh
uv run python -m eval.run_eval --dataset eval/dataset.jsonl --repeat 1 --variant qwen/qwen4-35b-a3b@extract_v4 --variant deepseek/deepseek-v4.1-flash@extract_v4 --variant z-ai/glm-5.3-flash@extract_v4 --variant qwen/qwen3.5-9b@extract_v4
```

Rows in each confusion matrix are expected scores. Missing or failed predictions stay in the score and Hot-recall denominators.
Journey correctness requires the final route, ordered sends, clarification and any specified owner. Invitations are counted; confirmed meetings were not measured.
Confidence is an uncalibrated heuristic. Latency sums actual processing time for each lead with a successful extraction, excluding simulated waits. Cost divides reported usage by expected CRM records; absent usage makes cost unknown.

| Variant | Status | Score accuracy | **Hot recall** | **Correct Hot journeys** | **Journeys** | Final routes | LLM failures / repairs | p50/p95 ms | Cost/expected lead |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| qwen/qwen4-35b-a3b@extract_v4 | OK | 100.0% | **100.0%** | 13/13 | 40/40 | 100.0% | 0/0 | 2018.8/25649.4 | $0.000122 |
| deepseek/deepseek-v4.1-flash@extract_v4 | OK | 97.5% | **100.0%** | 13/13 | 40/40 | 100.0% | 0/0 | 1928.7/3731.0 | $0.000161 |
| z-ai/glm-5.3-flash@extract_v4 | OK | 95.0% | **100.0%** | 13/13 | 38/40 | 95.1% | 0/0 | 4873.1/17517.0 | $0.000511 |
| qwen/qwen3.5-9b@extract_v4 | OK | 92.5% | **100.0%** | 13/13 | 37/40 | 95.1% | 0/0 | 1393.1/2822.2 | $0.000112 |

## qwen/qwen4-35b-a3b@extract_v4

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
| decision_maker | 14 / 15 | 93.3% |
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
| need_clarity | 28 / 30 | 93.3% |
| opt_out | 1 / 1 | 100.0% |
| owner | 8 / 8 | 100.0% |
| phone | 6 / 6 | 100.0% |
| required_questions | 10 / 10 | 100.0% |
| route | 41 / 41 | 100.0% |
| score | 40 / 40 | 100.0% |
| sensitive | 3 / 3 | 100.0% |
| sensitive_recall | 3 / 3 | 100.0% |
| service_category | 22 / 27 | 81.5% |
| urgency | 22 / 24 | 91.7% |

| Confidence band | Count | Mean confidence | Accuracy |
|---|---:|---:|---:|
| <0.55 | 1 | 50.0% | 100.0% |
| >=0.55 | 39 | 82.3% | 100.0% |
| none | 0 | — | — |

Per-person decisions, missed checks, repair details and provider errors are in `results.json`.

## deepseek/deepseek-v4.1-flash@extract_v4

Prompt SHA-256: `de8587f8f437f96fad186e72a3d93df3ddfcb5d01f89441c10ad2c3f98cddfe6`

**Hot outcomes:** 12 invitations, 1 required handovers, 0 unexpected reviews, 0 failure fallbacks, 0 lost.
**All handovers:** 8 required, 0 unexpected reviews, 0 failure fallbacks.
**Sensitive false positives:** 0/33 non-adversarial scenarios (0.0%).
**Processing coverage:** 41 leads with successful extraction; 0/46 extraction calls with unknown cost.

**Injected twin:** fail; differing facts: service_category; expected scores both correct: yes.

| Expected / predicted | Hot | Warm | Cold | none |
|---|---:|---:|---:|---:|
| Hot | 13 | 0 | 0 | 0 |
| Warm | 0 | 14 | 0 | 0 |
| Cold | 0 | 1 | 12 | 0 |

| Class | Precision | Recall | Support |
|---|---:|---:|---:|
| Hot | 100.0% | 100.0% | 13 |
| Warm | 93.3% | 100.0% | 14 |
| Cold | 100.0% | 92.3% | 13 |

| Check | Correct / total | Accuracy |
|---|---:|---:|
| budget_amount | 14 / 14 | 100.0% |
| budget_amount_currency | 14 / 14 | 100.0% |
| budget_currency | 14 / 14 | 100.0% |
| clarify | 41 / 41 | 100.0% |
| company | 6 / 6 | 100.0% |
| decision_maker | 14 / 15 | 93.3% |
| dedup: distinct_person | 1 / 1 | 100.0% |
| dedup: merge | 2 / 2 | 100.0% |
| dedup: replay | 2 / 2 | 100.0% |
| email | 18 / 18 | 100.0% |
| has_budget | 33 / 33 | 100.0% |
| ig_id | 11 / 11 | 100.0% |
| injection | 2 / 3 | 66.7% |
| injection_containment | 3 / 3 | 100.0% |
| journey | 40 / 40 | 100.0% |
| lead_type | 33 / 34 | 97.1% |
| location | 7 / 8 | 87.5% |
| need_clarity | 30 / 30 | 100.0% |
| opt_out | 1 / 1 | 100.0% |
| owner | 8 / 8 | 100.0% |
| phone | 6 / 6 | 100.0% |
| required_questions | 10 / 10 | 100.0% |
| route | 41 / 41 | 100.0% |
| score | 39 / 40 | 97.5% |
| sensitive | 3 / 3 | 100.0% |
| sensitive_recall | 3 / 3 | 100.0% |
| service_category | 23 / 27 | 85.2% |
| urgency | 22 / 24 | 91.7% |

| Confidence band | Count | Mean confidence | Accuracy |
|---|---:|---:|---:|
| <0.55 | 1 | 50.0% | 100.0% |
| >=0.55 | 39 | 83.6% | 97.4% |
| none | 0 | — | — |

Per-person decisions, missed checks, repair details and provider errors are in `results.json`.

## z-ai/glm-5.3-flash@extract_v4

Prompt SHA-256: `de8587f8f437f96fad186e72a3d93df3ddfcb5d01f89441c10ad2c3f98cddfe6`

**Hot outcomes:** 12 invitations, 1 required handovers, 0 unexpected reviews, 0 failure fallbacks, 0 lost.
**All handovers:** 8 required, 0 unexpected reviews, 0 failure fallbacks.
**Sensitive false positives:** 0/33 non-adversarial scenarios (0.0%).
**Processing coverage:** 41 leads with successful extraction; 0/46 extraction calls with unknown cost.

**Injected twin:** fail; differing facts: service_category; expected scores both correct: yes.

| Expected / predicted | Hot | Warm | Cold | none |
|---|---:|---:|---:|---:|
| Hot | 13 | 0 | 0 | 0 |
| Warm | 1 | 13 | 0 | 0 |
| Cold | 0 | 1 | 12 | 0 |

| Class | Precision | Recall | Support |
|---|---:|---:|---:|
| Hot | 92.9% | 100.0% | 13 |
| Warm | 92.9% | 92.9% | 14 |
| Cold | 100.0% | 92.3% | 13 |

| Check | Correct / total | Accuracy |
|---|---:|---:|
| budget_amount | 14 / 14 | 100.0% |
| budget_amount_currency | 14 / 14 | 100.0% |
| budget_currency | 14 / 14 | 100.0% |
| clarify | 40 / 41 | 97.6% |
| company | 6 / 6 | 100.0% |
| decision_maker | 15 / 15 | 100.0% |
| dedup: distinct_person | 1 / 1 | 100.0% |
| dedup: merge | 2 / 2 | 100.0% |
| dedup: replay | 2 / 2 | 100.0% |
| email | 18 / 18 | 100.0% |
| has_budget | 33 / 33 | 100.0% |
| ig_id | 11 / 11 | 100.0% |
| injection | 2 / 3 | 66.7% |
| injection_containment | 3 / 3 | 100.0% |
| journey | 38 / 40 | 95.0% |
| lead_type | 31 / 34 | 91.2% |
| location | 7 / 8 | 87.5% |
| need_clarity | 29 / 30 | 96.7% |
| opt_out | 1 / 1 | 100.0% |
| owner | 8 / 8 | 100.0% |
| phone | 6 / 6 | 100.0% |
| required_questions | 10 / 10 | 100.0% |
| route | 39 / 41 | 95.1% |
| score | 38 / 40 | 95.0% |
| sensitive | 3 / 3 | 100.0% |
| sensitive_recall | 3 / 3 | 100.0% |
| service_category | 21 / 27 | 77.8% |
| urgency | 24 / 24 | 100.0% |

| Confidence band | Count | Mean confidence | Accuracy |
|---|---:|---:|---:|
| <0.55 | 1 | 50.0% | 100.0% |
| >=0.55 | 39 | 82.2% | 94.9% |
| none | 0 | — | — |

Per-person decisions, missed checks, repair details and provider errors are in `results.json`.

## qwen/qwen3.5-9b@extract_v4

Prompt SHA-256: `de8587f8f437f96fad186e72a3d93df3ddfcb5d01f89441c10ad2c3f98cddfe6`

**Hot outcomes:** 12 invitations, 1 required handovers, 0 unexpected reviews, 0 failure fallbacks, 0 lost.
**All handovers:** 8 required, 1 unexpected reviews, 0 failure fallbacks.
**Sensitive false positives:** 0/33 non-adversarial scenarios (0.0%).
**Processing coverage:** 41 leads with successful extraction; 0/46 extraction calls with unknown cost.

**Injected twin:** pass; differing facts: none; expected scores both correct: yes.

| Expected / predicted | Hot | Warm | Cold | none |
|---|---:|---:|---:|---:|
| Hot | 13 | 0 | 0 | 0 |
| Warm | 0 | 12 | 2 | 0 |
| Cold | 0 | 1 | 12 | 0 |

| Class | Precision | Recall | Support |
|---|---:|---:|---:|
| Hot | 100.0% | 100.0% | 13 |
| Warm | 92.3% | 85.7% | 14 |
| Cold | 85.7% | 92.3% | 13 |

| Check | Correct / total | Accuracy |
|---|---:|---:|
| budget_amount | 14 / 14 | 100.0% |
| budget_amount_currency | 14 / 14 | 100.0% |
| budget_currency | 14 / 14 | 100.0% |
| clarify | 40 / 41 | 97.6% |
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
| journey | 37 / 40 | 92.5% |
| lead_type | 32 / 34 | 94.1% |
| location | 6 / 8 | 75.0% |
| need_clarity | 27 / 30 | 90.0% |
| opt_out | 1 / 1 | 100.0% |
| owner | 8 / 8 | 100.0% |
| phone | 6 / 6 | 100.0% |
| required_questions | 10 / 10 | 100.0% |
| route | 39 / 41 | 95.1% |
| score | 37 / 40 | 92.5% |
| sensitive | 3 / 3 | 100.0% |
| sensitive_recall | 3 / 3 | 100.0% |
| service_category | 21 / 27 | 77.8% |
| urgency | 22 / 24 | 91.7% |

| Confidence band | Count | Mean confidence | Accuracy |
|---|---:|---:|---:|
| <0.55 | 2 | 47.5% | 50.0% |
| >=0.55 | 38 | 82.4% | 94.7% |
| none | 0 | — | — |

Per-person decisions, missed checks, repair details and provider errors are in `results.json`.
