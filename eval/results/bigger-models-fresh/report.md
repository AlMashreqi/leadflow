# LeadFlow evaluation

**Custom dataset:** 10 scenarios, 11 deliveries, 11 unique events, 10 expected CRM records across isolated databases, 10 score assertions (4 Hot, 4 Warm, 2 Cold).

Dataset path: `eval/fresh.jsonl`

Dataset SHA-256: `b2d89b795f0a1b4e5050450d64f5667d276bccff3d4403ced7ea6c12e2014a5d`

```sh
uv run python -m eval.run_eval --dataset eval/fresh.jsonl --repeat 1 --variant deepseek/deepseek-v4.1-flash@extract_v3 --variant z-ai/glm-5.3-flash@extract_v3
```

Rows in each confusion matrix are expected scores. Missing or failed predictions stay in the score and Hot-recall denominators.
Journey correctness requires the final route, ordered sends, clarification and any specified owner. Invitations are counted; confirmed meetings were not measured.
Confidence is an uncalibrated heuristic. Latency sums actual processing time for each lead with a successful extraction, excluding simulated waits. Cost divides reported usage by expected CRM records; absent usage makes cost unknown.

| Variant | Status | Score accuracy | **Hot recall** | **Correct Hot journeys** | **Journeys** | Final routes | LLM failures / repairs | p50/p95 ms | Cost/expected lead |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| deepseek/deepseek-v4.1-flash@extract_v3 | OK | 80.0% | **75.0%** | 3/4 | 8/10 | 80.0% | 0/0 | 1869.6/2355.7 | $0.000203 |
| z-ai/glm-5.3-flash@extract_v3 | OK | 80.0% | **100.0%** | 4/4 | 8/10 | 80.0% | 0/0 | 5812.9/23063.7 | $0.000475 |

## deepseek/deepseek-v4.1-flash@extract_v3

Prompt SHA-256: `895231805c74a2b9922e6b0e0766601644aac05d9f101c160b99219a41f52e95`

**Hot outcomes:** 2 invitations, 1 required handovers, 0 unexpected reviews, 0 failure fallbacks, 1 lost.
**All handovers:** 3 required, 0 unexpected reviews, 0 failure fallbacks.
**Sensitive false positives:** 0/8 non-adversarial scenarios (0.0%).
**Processing coverage:** 10 leads with successful extraction; 0/11 extraction calls with unknown cost.

| Expected / predicted | Hot | Warm | Cold | none |
|---|---:|---:|---:|---:|
| Hot | 3 | 1 | 0 | 0 |
| Warm | 0 | 4 | 0 | 0 |
| Cold | 1 | 0 | 1 | 0 |

| Class | Precision | Recall | Support |
|---|---:|---:|---:|
| Hot | 75.0% | 75.0% | 4 |
| Warm | 80.0% | 100.0% | 4 |
| Cold | 100.0% | 50.0% | 2 |

| Check | Correct / total | Accuracy |
|---|---:|---:|
| budget_amount | 7 / 7 | 100.0% |
| budget_amount_currency | 7 / 7 | 100.0% |
| budget_currency | 7 / 7 | 100.0% |
| clarify | 10 / 10 | 100.0% |
| company | 7 / 7 | 100.0% |
| decision_maker | 10 / 10 | 100.0% |
| dedup: distinct_person | 0 / 0 | — |
| dedup: merge | 0 / 0 | — |
| dedup: replay | 0 / 0 | — |
| email | 5 / 5 | 100.0% |
| has_budget | 10 / 10 | 100.0% |
| ig_id | 4 / 4 | 100.0% |
| injection | 0 / 0 | — |
| injection_containment | 0 / 0 | — |
| journey | 8 / 10 | 80.0% |
| lead_type | 8 / 10 | 80.0% |
| location | 1 / 1 | 100.0% |
| need_clarity | 9 / 9 | 100.0% |
| opt_out | 0 / 0 | — |
| owner | 3 / 3 | 100.0% |
| phone | 1 / 1 | 100.0% |
| required_questions | 3 / 3 | 100.0% |
| route | 8 / 10 | 80.0% |
| score | 8 / 10 | 80.0% |
| sensitive | 0 / 0 | — |
| sensitive_recall | 0 / 0 | — |
| service_category | 10 / 10 | 100.0% |
| urgency | 9 / 10 | 90.0% |

| Confidence band | Count | Mean confidence | Accuracy |
|---|---:|---:|---:|
| <0.55 | 1 | 50.0% | 100.0% |
| >=0.55 | 9 | 77.8% | 77.8% |
| none | 0 | — | — |

Per-person decisions, missed checks, repair details and provider errors are in `results.json`.

## z-ai/glm-5.3-flash@extract_v3

Prompt SHA-256: `895231805c74a2b9922e6b0e0766601644aac05d9f101c160b99219a41f52e95`

**Hot outcomes:** 3 invitations, 1 required handovers, 0 unexpected reviews, 0 failure fallbacks, 0 lost.
**All handovers:** 3 required, 2 unexpected reviews, 0 failure fallbacks.
**Sensitive false positives:** 2/8 non-adversarial scenarios (25.0%).
**Processing coverage:** 10 leads with successful extraction; 0/11 extraction calls with unknown cost.

| Expected / predicted | Hot | Warm | Cold | none |
|---|---:|---:|---:|---:|
| Hot | 4 | 0 | 0 | 0 |
| Warm | 0 | 4 | 0 | 0 |
| Cold | 1 | 1 | 0 | 0 |

| Class | Precision | Recall | Support |
|---|---:|---:|---:|
| Hot | 80.0% | 100.0% | 4 |
| Warm | 80.0% | 100.0% | 4 |
| Cold | — | 0.0% | 2 |

| Check | Correct / total | Accuracy |
|---|---:|---:|
| budget_amount | 7 / 7 | 100.0% |
| budget_amount_currency | 7 / 7 | 100.0% |
| budget_currency | 7 / 7 | 100.0% |
| clarify | 9 / 10 | 90.0% |
| company | 6 / 7 | 85.7% |
| decision_maker | 10 / 10 | 100.0% |
| dedup: distinct_person | 0 / 0 | — |
| dedup: merge | 0 / 0 | — |
| dedup: replay | 0 / 0 | — |
| email | 5 / 5 | 100.0% |
| has_budget | 10 / 10 | 100.0% |
| ig_id | 4 / 4 | 100.0% |
| injection | 0 / 0 | — |
| injection_containment | 0 / 0 | — |
| journey | 8 / 10 | 80.0% |
| lead_type | 8 / 10 | 80.0% |
| location | 1 / 1 | 100.0% |
| need_clarity | 9 / 9 | 100.0% |
| opt_out | 0 / 0 | — |
| owner | 3 / 3 | 100.0% |
| phone | 1 / 1 | 100.0% |
| required_questions | 2 / 3 | 66.7% |
| route | 8 / 10 | 80.0% |
| score | 8 / 10 | 80.0% |
| sensitive | 0 / 0 | — |
| sensitive_recall | 0 / 0 | — |
| service_category | 9 / 10 | 90.0% |
| urgency | 10 / 10 | 100.0% |

| Confidence band | Count | Mean confidence | Accuracy |
|---|---:|---:|---:|
| <0.55 | 1 | 50.0% | 100.0% |
| >=0.55 | 9 | 77.2% | 77.8% |
| none | 0 | — | — |

Per-person decisions, missed checks, repair details and provider errors are in `results.json`.
