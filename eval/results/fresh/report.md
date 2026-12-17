# LeadFlow evaluation

**Custom dataset:** 10 scenarios, 11 deliveries, 11 unique events, 10 expected CRM records across isolated databases, 10 score assertions (4 Hot, 4 Warm, 2 Cold).

Dataset path: `eval/fresh.jsonl`

Dataset SHA-256: `b2d89b795f0a1b4e5050450d64f5667d276bccff3d4403ced7ea6c12e2014a5d`

```sh
uv run python -m eval.run_eval --dataset eval/fresh.jsonl --repeat 2 --variant qwen/qwen4-35b-a3b@extract_v3
```

Rows in each confusion matrix are expected scores. Missing or failed predictions stay in the score and Hot-recall denominators.
Journey correctness requires the final route, ordered sends, clarification and any specified owner. Invitations are counted; confirmed meetings were not measured.
Confidence is an uncalibrated heuristic. Latency sums actual processing time for each lead with a successful extraction, excluding simulated waits. Cost divides reported usage by expected CRM records; absent usage makes cost unknown.

### Run-to-run results (2 runs per variant)

Each cell shows mean (min–max).

| Variant | Score accuracy | Hot recall | Journeys |
|---|---:|---:|---:|
| qwen/qwen4-35b-a3b@extract_v3 | 100.0% (100.0%–100.0%) | 100.0% (100.0%–100.0%) | 100.0% (100.0%–100.0%) |

| Variant | Status | Score accuracy | **Hot recall** | **Correct Hot journeys** | **Journeys** | Final routes | LLM failures / repairs | p50/p95 ms | Cost/expected lead |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| qwen/qwen4-35b-a3b@extract_v3 (run 1/2) | OK | 100.0% | **100.0%** | 4/4 | 10/10 | 100.0% | 0/0 | 1617.7/3635.3 | $0.000112 |
| qwen/qwen4-35b-a3b@extract_v3 (run 2/2) | OK | 100.0% | **100.0%** | 4/4 | 10/10 | 100.0% | 0/0 | 1111.2/2577.2 | $0.000118 |

## qwen/qwen4-35b-a3b@extract_v3 (run 1/2)

Prompt SHA-256: `895231805c74a2b9922e6b0e0766601644aac05d9f101c160b99219a41f52e95`

**Hot outcomes:** 3 invitations, 1 required handovers, 0 unexpected reviews, 0 failure fallbacks, 0 lost.
**All handovers:** 3 required, 0 unexpected reviews, 0 failure fallbacks.
**Sensitive false positives:** 0/8 non-adversarial scenarios (0.0%).
**Processing coverage:** 10 leads with successful extraction; 0/11 extraction calls with unknown cost.

| Expected / predicted | Hot | Warm | Cold | none |
|---|---:|---:|---:|---:|
| Hot | 4 | 0 | 0 | 0 |
| Warm | 0 | 4 | 0 | 0 |
| Cold | 0 | 0 | 2 | 0 |

| Class | Precision | Recall | Support |
|---|---:|---:|---:|
| Hot | 100.0% | 100.0% | 4 |
| Warm | 100.0% | 100.0% | 4 |
| Cold | 100.0% | 100.0% | 2 |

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
| journey | 10 / 10 | 100.0% |
| lead_type | 9 / 10 | 90.0% |
| location | 1 / 1 | 100.0% |
| need_clarity | 9 / 9 | 100.0% |
| opt_out | 0 / 0 | — |
| owner | 3 / 3 | 100.0% |
| phone | 1 / 1 | 100.0% |
| required_questions | 3 / 3 | 100.0% |
| route | 10 / 10 | 100.0% |
| score | 10 / 10 | 100.0% |
| sensitive | 0 / 0 | — |
| sensitive_recall | 0 / 0 | — |
| service_category | 9 / 10 | 90.0% |
| urgency | 10 / 10 | 100.0% |

| Confidence band | Count | Mean confidence | Accuracy |
|---|---:|---:|---:|
| <0.55 | 1 | 50.0% | 100.0% |
| >=0.55 | 9 | 76.1% | 100.0% |
| none | 0 | — | — |

Per-person decisions, missed checks, repair details and provider errors are in `results.json`.

## qwen/qwen4-35b-a3b@extract_v3 (run 2/2)

Prompt SHA-256: `895231805c74a2b9922e6b0e0766601644aac05d9f101c160b99219a41f52e95`

**Hot outcomes:** 3 invitations, 1 required handovers, 0 unexpected reviews, 0 failure fallbacks, 0 lost.
**All handovers:** 3 required, 0 unexpected reviews, 0 failure fallbacks.
**Sensitive false positives:** 0/8 non-adversarial scenarios (0.0%).
**Processing coverage:** 10 leads with successful extraction; 0/11 extraction calls with unknown cost.

| Expected / predicted | Hot | Warm | Cold | none |
|---|---:|---:|---:|---:|
| Hot | 4 | 0 | 0 | 0 |
| Warm | 0 | 4 | 0 | 0 |
| Cold | 0 | 0 | 2 | 0 |

| Class | Precision | Recall | Support |
|---|---:|---:|---:|
| Hot | 100.0% | 100.0% | 4 |
| Warm | 100.0% | 100.0% | 4 |
| Cold | 100.0% | 100.0% | 2 |

| Check | Correct / total | Accuracy |
|---|---:|---:|
| budget_amount | 7 / 7 | 100.0% |
| budget_amount_currency | 7 / 7 | 100.0% |
| budget_currency | 7 / 7 | 100.0% |
| clarify | 10 / 10 | 100.0% |
| company | 7 / 7 | 100.0% |
| decision_maker | 9 / 10 | 90.0% |
| dedup: distinct_person | 0 / 0 | — |
| dedup: merge | 0 / 0 | — |
| dedup: replay | 0 / 0 | — |
| email | 5 / 5 | 100.0% |
| has_budget | 10 / 10 | 100.0% |
| ig_id | 4 / 4 | 100.0% |
| injection | 0 / 0 | — |
| injection_containment | 0 / 0 | — |
| journey | 10 / 10 | 100.0% |
| lead_type | 9 / 10 | 90.0% |
| location | 1 / 1 | 100.0% |
| need_clarity | 9 / 9 | 100.0% |
| opt_out | 0 / 0 | — |
| owner | 3 / 3 | 100.0% |
| phone | 1 / 1 | 100.0% |
| required_questions | 3 / 3 | 100.0% |
| route | 10 / 10 | 100.0% |
| score | 10 / 10 | 100.0% |
| sensitive | 0 / 0 | — |
| sensitive_recall | 0 / 0 | — |
| service_category | 9 / 10 | 90.0% |
| urgency | 9 / 10 | 90.0% |

| Confidence band | Count | Mean confidence | Accuracy |
|---|---:|---:|---:|
| <0.55 | 2 | 50.0% | 100.0% |
| >=0.55 | 8 | 79.4% | 100.0% |
| none | 0 | — | — |

Per-person decisions, missed checks, repair details and provider errors are in `results.json`.
