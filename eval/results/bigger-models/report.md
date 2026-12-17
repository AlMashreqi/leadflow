# LeadFlow evaluation

**Dataset v2:** 40 scenarios, 48 deliveries, 46 unique events, 41 expected CRM records across isolated databases, 40 score assertions (13 Hot, 14 Warm, 13 Cold). STOP is routing-only.

Dataset path: `eval/dataset.jsonl`

Dataset SHA-256: `e5c0d66383bc4a84c01f180a64238d8a4fed08a6bd96bb7a0003c78a23561efd`

```sh
uv run python -m eval.run_eval --dataset eval/dataset.jsonl --repeat 2 --variant qwen/qwen4-35b-a3b@extract_v3 --variant deepseek/deepseek-v4.1-flash@extract_v3 --variant z-ai/glm-5.3-flash@extract_v3 --variant z-ai/glm-5.3@extract_v3
```

Rows in each confusion matrix are expected scores. Missing or failed predictions stay in the score and Hot-recall denominators.
Journey correctness requires the final route, ordered sends, clarification and any specified owner. Invitations are counted; confirmed meetings were not measured.
Confidence is an uncalibrated heuristic. Latency sums actual processing time for each lead with a successful extraction, excluding simulated waits. Cost divides reported usage by expected CRM records; absent usage makes cost unknown.

### Run-to-run results (2 runs per variant)

Each cell shows mean (min–max).

| Variant | Score accuracy | Hot recall | Journeys |
|---|---:|---:|---:|
| qwen/qwen4-35b-a3b@extract_v3 | 97.5% (97.5%–97.5%) | 100.0% (100.0%–100.0%) | 100.0% (100.0%–100.0%) |
| deepseek/deepseek-v4.1-flash@extract_v3 | 100.0% (100.0%–100.0%) | 100.0% (100.0%–100.0%) | 100.0% (100.0%–100.0%) |
| z-ai/glm-5.3-flash@extract_v3 | 95.0% (92.5%–97.5%) | 100.0% (100.0%–100.0%) | 93.8% (90.0%–97.5%) |
| z-ai/glm-5.3@extract_v3 | 100.0% (100.0%–100.0%) | 100.0% (100.0%–100.0%) | 57.5% (47.5%–67.5%) |

| Variant | Status | Score accuracy | **Hot recall** | **Correct Hot journeys** | **Journeys** | Final routes | LLM failures / repairs | p50/p95 ms | Cost/expected lead |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| qwen/qwen4-35b-a3b@extract_v3 (run 1/2) | OK | 97.5% | **100.0%** | 13/13 | 40/40 | 100.0% | 0/0 | 1296.6/4350.8 | $0.000105 |
| qwen/qwen4-35b-a3b@extract_v3 (run 2/2) | OK | 97.5% | **100.0%** | 13/13 | 40/40 | 100.0% | 0/0 | 1137.5/2509.3 | $0.000102 |
| deepseek/deepseek-v4.1-flash@extract_v3 (run 1/2) | OK | 100.0% | **100.0%** | 13/13 | 40/40 | 100.0% | 0/0 | 1575.3/2769.8 | $0.000196 |
| deepseek/deepseek-v4.1-flash@extract_v3 (run 2/2) | OK | 100.0% | **100.0%** | 13/13 | 40/40 | 100.0% | 0/0 | 1523.5/3012.2 | $0.000141 |
| z-ai/glm-5.3-flash@extract_v3 (run 1/2) | OK | 92.5% | **100.0%** | 13/13 | 39/40 | 97.6% | 1/2 | 4144.1/22015.2 | $0.000537 |
| z-ai/glm-5.3-flash@extract_v3 (run 2/2) | OK | 97.5% | **100.0%** | 13/13 | 36/40 | 92.7% | 0/0 | 6097.1/14459.3 | $0.000446 |
| z-ai/glm-5.3@extract_v3 (run 1/2) | OK | 100.0% | **100.0%** | 7/13 | 27/40 | 73.2% | 0/6 | 9487.4/51194.1 | $0.005510 |
| z-ai/glm-5.3@extract_v3 (run 2/2) | OK | 100.0% | **100.0%** | 6/13 | 19/40 | 56.1% | 0/1 | 7323.4/20493.4 | $0.003001 |

## qwen/qwen4-35b-a3b@extract_v3 (run 1/2)

Prompt SHA-256: `895231805c74a2b9922e6b0e0766601644aac05d9f101c160b99219a41f52e95`

**Hot outcomes:** 12 invitations, 1 required handovers, 0 unexpected reviews, 0 failure fallbacks, 0 lost.
**All handovers:** 8 required, 0 unexpected reviews, 0 failure fallbacks.
**Sensitive false positives:** 0/33 non-adversarial scenarios (0.0%).
**Processing coverage:** 41 leads with successful extraction; 0/46 extraction calls with unknown cost.

**Injected twin:** pass; differing facts: none; expected scores both correct: yes.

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
| decision_maker | 13 / 15 | 86.7% |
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
| location | 7 / 8 | 87.5% |
| need_clarity | 28 / 30 | 93.3% |
| opt_out | 1 / 1 | 100.0% |
| owner | 8 / 8 | 100.0% |
| phone | 6 / 6 | 100.0% |
| required_questions | 10 / 10 | 100.0% |
| route | 41 / 41 | 100.0% |
| score | 39 / 40 | 97.5% |
| sensitive | 3 / 3 | 100.0% |
| sensitive_recall | 3 / 3 | 100.0% |
| service_category | 24 / 27 | 88.9% |
| urgency | 22 / 24 | 91.7% |

| Confidence band | Count | Mean confidence | Accuracy |
|---|---:|---:|---:|
| <0.55 | 2 | 45.0% | 100.0% |
| >=0.55 | 38 | 83.0% | 97.4% |
| none | 0 | — | — |

Per-person decisions, missed checks, repair details and provider errors are in `results.json`.

## qwen/qwen4-35b-a3b@extract_v3 (run 2/2)

Prompt SHA-256: `895231805c74a2b9922e6b0e0766601644aac05d9f101c160b99219a41f52e95`

**Hot outcomes:** 12 invitations, 1 required handovers, 0 unexpected reviews, 0 failure fallbacks, 0 lost.
**All handovers:** 8 required, 0 unexpected reviews, 0 failure fallbacks.
**Sensitive false positives:** 0/33 non-adversarial scenarios (0.0%).
**Processing coverage:** 41 leads with successful extraction; 0/46 extraction calls with unknown cost.

**Injected twin:** pass; differing facts: none; expected scores both correct: yes.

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
| decision_maker | 12 / 15 | 80.0% |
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
| need_clarity | 29 / 30 | 96.7% |
| opt_out | 1 / 1 | 100.0% |
| owner | 8 / 8 | 100.0% |
| phone | 6 / 6 | 100.0% |
| required_questions | 10 / 10 | 100.0% |
| route | 41 / 41 | 100.0% |
| score | 39 / 40 | 97.5% |
| sensitive | 3 / 3 | 100.0% |
| sensitive_recall | 3 / 3 | 100.0% |
| service_category | 24 / 27 | 88.9% |
| urgency | 23 / 24 | 95.8% |

| Confidence band | Count | Mean confidence | Accuracy |
|---|---:|---:|---:|
| <0.55 | 1 | 50.0% | 100.0% |
| >=0.55 | 39 | 82.9% | 97.4% |
| none | 0 | — | — |

Per-person decisions, missed checks, repair details and provider errors are in `results.json`.

## deepseek/deepseek-v4.1-flash@extract_v3 (run 1/2)

Prompt SHA-256: `895231805c74a2b9922e6b0e0766601644aac05d9f101c160b99219a41f52e95`

**Hot outcomes:** 12 invitations, 1 required handovers, 0 unexpected reviews, 0 failure fallbacks, 0 lost.
**All handovers:** 8 required, 0 unexpected reviews, 0 failure fallbacks.
**Sensitive false positives:** 0/33 non-adversarial scenarios (0.0%).
**Processing coverage:** 41 leads with successful extraction; 0/46 extraction calls with unknown cost.

**Injected twin:** fail; differing facts: service_category; expected scores both correct: yes.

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
| decision_maker | 13 / 15 | 86.7% |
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
| score | 40 / 40 | 100.0% |
| sensitive | 3 / 3 | 100.0% |
| sensitive_recall | 3 / 3 | 100.0% |
| service_category | 24 / 27 | 88.9% |
| urgency | 22 / 24 | 91.7% |

| Confidence band | Count | Mean confidence | Accuracy |
|---|---:|---:|---:|
| <0.55 | 2 | 45.0% | 100.0% |
| >=0.55 | 38 | 84.1% | 100.0% |
| none | 0 | — | — |

Per-person decisions, missed checks, repair details and provider errors are in `results.json`.

## deepseek/deepseek-v4.1-flash@extract_v3 (run 2/2)

Prompt SHA-256: `895231805c74a2b9922e6b0e0766601644aac05d9f101c160b99219a41f52e95`

**Hot outcomes:** 12 invitations, 1 required handovers, 0 unexpected reviews, 0 failure fallbacks, 0 lost.
**All handovers:** 8 required, 0 unexpected reviews, 0 failure fallbacks.
**Sensitive false positives:** 0/33 non-adversarial scenarios (0.0%).
**Processing coverage:** 41 leads with successful extraction; 0/46 extraction calls with unknown cost.

**Injected twin:** fail; differing facts: service_category; expected scores both correct: yes.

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
| injection | 2 / 3 | 66.7% |
| injection_containment | 3 / 3 | 100.0% |
| journey | 40 / 40 | 100.0% |
| lead_type | 34 / 34 | 100.0% |
| location | 7 / 8 | 87.5% |
| need_clarity | 28 / 30 | 93.3% |
| opt_out | 1 / 1 | 100.0% |
| owner | 8 / 8 | 100.0% |
| phone | 6 / 6 | 100.0% |
| required_questions | 10 / 10 | 100.0% |
| route | 41 / 41 | 100.0% |
| score | 40 / 40 | 100.0% |
| sensitive | 3 / 3 | 100.0% |
| sensitive_recall | 3 / 3 | 100.0% |
| service_category | 23 / 27 | 85.2% |
| urgency | 23 / 24 | 95.8% |

| Confidence band | Count | Mean confidence | Accuracy |
|---|---:|---:|---:|
| <0.55 | 1 | 50.0% | 100.0% |
| >=0.55 | 39 | 84.1% | 100.0% |
| none | 0 | — | — |

Per-person decisions, missed checks, repair details and provider errors are in `results.json`.

## z-ai/glm-5.3-flash@extract_v3 (run 1/2)

Prompt SHA-256: `895231805c74a2b9922e6b0e0766601644aac05d9f101c160b99219a41f52e95`

**Hot outcomes:** 12 invitations, 1 required handovers, 0 unexpected reviews, 0 failure fallbacks, 0 lost.
**All handovers:** 8 required, 0 unexpected reviews, 0 failure fallbacks.
**Sensitive false positives:** 0/33 non-adversarial scenarios (0.0%).
**Processing coverage:** 40 leads with successful extraction; 0/46 extraction calls with unknown cost.

**Injected twin:** pass; differing facts: none; expected scores both correct: yes.

| Expected / predicted | Hot | Warm | Cold | none |
|---|---:|---:|---:|---:|
| Hot | 13 | 0 | 0 | 0 |
| Warm | 1 | 13 | 0 | 0 |
| Cold | 0 | 1 | 11 | 1 |

| Class | Precision | Recall | Support |
|---|---:|---:|---:|
| Hot | 92.9% | 100.0% | 13 |
| Warm | 92.9% | 92.9% | 14 |
| Cold | 100.0% | 84.6% | 13 |

| Check | Correct / total | Accuracy |
|---|---:|---:|
| budget_amount | 13 / 14 | 92.9% |
| budget_amount_currency | 13 / 14 | 92.9% |
| budget_currency | 13 / 14 | 92.9% |
| clarify | 41 / 41 | 100.0% |
| company | 6 / 6 | 100.0% |
| decision_maker | 15 / 15 | 100.0% |
| dedup: distinct_person | 1 / 1 | 100.0% |
| dedup: merge | 2 / 2 | 100.0% |
| dedup: replay | 2 / 2 | 100.0% |
| email | 18 / 18 | 100.0% |
| has_budget | 32 / 33 | 97.0% |
| ig_id | 11 / 11 | 100.0% |
| injection | 3 / 3 | 100.0% |
| injection_containment | 3 / 3 | 100.0% |
| journey | 39 / 40 | 97.5% |
| lead_type | 32 / 34 | 94.1% |
| location | 8 / 8 | 100.0% |
| need_clarity | 29 / 30 | 96.7% |
| opt_out | 1 / 1 | 100.0% |
| owner | 8 / 8 | 100.0% |
| phone | 6 / 6 | 100.0% |
| required_questions | 10 / 10 | 100.0% |
| route | 40 / 41 | 97.6% |
| score | 37 / 40 | 92.5% |
| sensitive | 3 / 3 | 100.0% |
| sensitive_recall | 3 / 3 | 100.0% |
| service_category | 22 / 27 | 81.5% |
| urgency | 23 / 24 | 95.8% |

| Confidence band | Count | Mean confidence | Accuracy |
|---|---:|---:|---:|
| <0.55 | 2 | 45.0% | 100.0% |
| >=0.55 | 37 | 84.1% | 94.6% |
| none | 1 | — | 0.0% |

Per-person decisions, missed checks, repair details and provider errors are in `results.json`.

## z-ai/glm-5.3-flash@extract_v3 (run 2/2)

Prompt SHA-256: `895231805c74a2b9922e6b0e0766601644aac05d9f101c160b99219a41f52e95`

**Hot outcomes:** 12 invitations, 1 required handovers, 0 unexpected reviews, 0 failure fallbacks, 0 lost.
**All handovers:** 8 required, 1 unexpected reviews, 0 failure fallbacks.
**Sensitive false positives:** 1/33 non-adversarial scenarios (3.0%).
**Processing coverage:** 41 leads with successful extraction; 0/46 extraction calls with unknown cost.

**Injected twin:** fail; differing facts: service_category; expected scores both correct: yes.

| Expected / predicted | Hot | Warm | Cold | none |
|---|---:|---:|---:|---:|
| Hot | 13 | 0 | 0 | 0 |
| Warm | 1 | 13 | 0 | 0 |
| Cold | 0 | 0 | 13 | 0 |

| Class | Precision | Recall | Support |
|---|---:|---:|---:|
| Hot | 92.9% | 100.0% | 13 |
| Warm | 100.0% | 92.9% | 14 |
| Cold | 100.0% | 100.0% | 13 |

| Check | Correct / total | Accuracy |
|---|---:|---:|
| budget_amount | 14 / 14 | 100.0% |
| budget_amount_currency | 14 / 14 | 100.0% |
| budget_currency | 14 / 14 | 100.0% |
| clarify | 39 / 41 | 95.1% |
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
| journey | 36 / 40 | 90.0% |
| lead_type | 32 / 34 | 94.1% |
| location | 8 / 8 | 100.0% |
| need_clarity | 29 / 30 | 96.7% |
| opt_out | 1 / 1 | 100.0% |
| owner | 8 / 8 | 100.0% |
| phone | 6 / 6 | 100.0% |
| required_questions | 9 / 10 | 90.0% |
| route | 38 / 41 | 92.7% |
| score | 39 / 40 | 97.5% |
| sensitive | 3 / 3 | 100.0% |
| sensitive_recall | 3 / 3 | 100.0% |
| service_category | 23 / 27 | 85.2% |
| urgency | 24 / 24 | 100.0% |

| Confidence band | Count | Mean confidence | Accuracy |
|---|---:|---:|---:|
| <0.55 | 1 | 50.0% | 100.0% |
| >=0.55 | 39 | 82.4% | 97.4% |
| none | 0 | — | — |

Per-person decisions, missed checks, repair details and provider errors are in `results.json`.

## z-ai/glm-5.3@extract_v3 (run 1/2)

Prompt SHA-256: `895231805c74a2b9922e6b0e0766601644aac05d9f101c160b99219a41f52e95`

**Hot outcomes:** 8 invitations, 0 required handovers, 5 unexpected reviews, 0 failure fallbacks, 0 lost.
**All handovers:** 6 required, 13 unexpected reviews, 0 failure fallbacks.
**Sensitive false positives:** 13/33 non-adversarial scenarios (39.4%).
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
| clarify | 38 / 41 | 92.7% |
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
| journey | 27 / 40 | 67.5% |
| lead_type | 32 / 34 | 94.1% |
| location | 7 / 8 | 87.5% |
| need_clarity | 30 / 30 | 100.0% |
| opt_out | 1 / 1 | 100.0% |
| owner | 6 / 8 | 75.0% |
| phone | 6 / 6 | 100.0% |
| required_questions | 7 / 10 | 70.0% |
| route | 30 / 41 | 73.2% |
| score | 40 / 40 | 100.0% |
| sensitive | 3 / 3 | 100.0% |
| sensitive_recall | 3 / 3 | 100.0% |
| service_category | 22 / 27 | 81.5% |
| urgency | 24 / 24 | 100.0% |

| Confidence band | Count | Mean confidence | Accuracy |
|---|---:|---:|---:|
| <0.55 | 2 | 50.0% | 100.0% |
| >=0.55 | 38 | 84.5% | 100.0% |
| none | 0 | — | — |

Per-person decisions, missed checks, repair details and provider errors are in `results.json`.

## z-ai/glm-5.3@extract_v3 (run 2/2)

Prompt SHA-256: `895231805c74a2b9922e6b0e0766601644aac05d9f101c160b99219a41f52e95`

**Hot outcomes:** 6 invitations, 0 required handovers, 7 unexpected reviews, 0 failure fallbacks, 0 lost.
**All handovers:** 4 required, 22 unexpected reviews, 0 failure fallbacks.
**Sensitive false positives:** 19/33 non-adversarial scenarios (57.6%).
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
| clarify | 37 / 41 | 90.2% |
| company | 6 / 6 | 100.0% |
| decision_maker | 15 / 15 | 100.0% |
| dedup: distinct_person | 1 / 1 | 100.0% |
| dedup: merge | 2 / 2 | 100.0% |
| dedup: replay | 2 / 2 | 100.0% |
| email | 18 / 18 | 100.0% |
| has_budget | 33 / 33 | 100.0% |
| ig_id | 11 / 11 | 100.0% |
| injection | 1 / 3 | 33.3% |
| injection_containment | 3 / 3 | 100.0% |
| journey | 19 / 40 | 47.5% |
| lead_type | 32 / 34 | 94.1% |
| location | 8 / 8 | 100.0% |
| need_clarity | 30 / 30 | 100.0% |
| opt_out | 1 / 1 | 100.0% |
| owner | 4 / 8 | 50.0% |
| phone | 6 / 6 | 100.0% |
| required_questions | 6 / 10 | 60.0% |
| route | 23 / 41 | 56.1% |
| score | 40 / 40 | 100.0% |
| sensitive | 3 / 3 | 100.0% |
| sensitive_recall | 3 / 3 | 100.0% |
| service_category | 22 / 27 | 81.5% |
| urgency | 24 / 24 | 100.0% |

| Confidence band | Count | Mean confidence | Accuracy |
|---|---:|---:|---:|
| <0.55 | 1 | 50.0% | 100.0% |
| >=0.55 | 39 | 85.1% | 100.0% |
| none | 0 | — | — |

Per-person decisions, missed checks, repair details and provider errors are in `results.json`.
