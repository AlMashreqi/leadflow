# LeadFlow evaluation

**Custom dataset:** 12 scenarios, 13 deliveries, 13 unique events, 12 expected CRM records across isolated databases, 12 score assertions (5 Hot, 4 Warm, 3 Cold).

Dataset path: `eval/heldout.jsonl`

Dataset SHA-256: `7a99d2a49bd5bf458425a98308dde8ca402621c9e7eae99a6ef01d84236a9261`

```sh
uv run python -m eval.run_eval --dataset eval/heldout.jsonl --repeat 2 --variant qwen/qwen4-35b-a3b@extract_v2 --variant qwen/qwen4-35b-a3b@extract_v3
```

Rows in each confusion matrix are expected scores. Missing or failed predictions stay in the score and Hot-recall denominators.
Journey correctness requires the final route, ordered sends, clarification and any specified owner. Invitations are counted; confirmed meetings were not measured.
Confidence is an uncalibrated heuristic. Latency sums actual processing time for each lead with a successful extraction, excluding simulated waits. Cost divides reported usage by expected CRM records; absent usage makes cost unknown.

### Run-to-run results (2 runs per variant)

Each cell shows mean (min–max).

| Variant | Score accuracy | Hot recall | Journeys |
|---|---:|---:|---:|
| qwen/qwen4-35b-a3b@extract_v2 | 91.7% (91.7%–91.7%) | 100.0% (100.0%–100.0%) | 91.7% (91.7%–91.7%) |
| qwen/qwen4-35b-a3b@extract_v3 | 100.0% (100.0%–100.0%) | 100.0% (100.0%–100.0%) | 100.0% (100.0%–100.0%) |

| Variant | Status | Score accuracy | **Hot recall** | **Correct Hot journeys** | **Journeys** | Final routes | LLM failures / repairs | p50/p95 ms | Cost/expected lead |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| qwen/qwen4-35b-a3b@extract_v2 (run 1/2) | OK | 91.7% | **100.0%** | 5/5 | 11/12 | 91.7% | 0/0 | 1584.1/2614.0 | $0.000110 |
| qwen/qwen4-35b-a3b@extract_v2 (run 2/2) | OK | 91.7% | **100.0%** | 5/5 | 11/12 | 91.7% | 0/0 | 1263.2/2462.3 | $0.000094 |
| qwen/qwen4-35b-a3b@extract_v3 (run 1/2) | OK | 100.0% | **100.0%** | 5/5 | 12/12 | 100.0% | 0/0 | 1423.1/2378.6 | $0.000111 |
| qwen/qwen4-35b-a3b@extract_v3 (run 2/2) | OK | 100.0% | **100.0%** | 5/5 | 12/12 | 100.0% | 0/0 | 1631.6/2966.8 | $0.000102 |

## qwen/qwen4-35b-a3b@extract_v2 (run 1/2)

Prompt SHA-256: `c99218940b5d668adf84206be21868c6f14c1a9f975c4202ddd9a88946b47c3e`

**Hot outcomes:** 5 invitations, 0 required handovers, 0 unexpected reviews, 0 failure fallbacks, 0 lost.
**All handovers:** 2 required, 0 unexpected reviews, 0 failure fallbacks.
**Sensitive false positives:** 0/11 non-adversarial scenarios (0.0%).
**Processing coverage:** 12 leads with successful extraction; 0/13 extraction calls with unknown cost.

| Expected / predicted | Hot | Warm | Cold | none |
|---|---:|---:|---:|---:|
| Hot | 5 | 0 | 0 | 0 |
| Warm | 0 | 4 | 0 | 0 |
| Cold | 0 | 1 | 2 | 0 |

| Class | Precision | Recall | Support |
|---|---:|---:|---:|
| Hot | 100.0% | 100.0% | 5 |
| Warm | 80.0% | 100.0% | 4 |
| Cold | 100.0% | 66.7% | 3 |

| Check | Correct / total | Accuracy |
|---|---:|---:|
| budget_amount | 6 / 6 | 100.0% |
| budget_amount_currency | 6 / 6 | 100.0% |
| budget_currency | 6 / 6 | 100.0% |
| clarify | 11 / 12 | 91.7% |
| company | 7 / 7 | 100.0% |
| decision_maker | 10 / 10 | 100.0% |
| dedup: distinct_person | 0 / 0 | — |
| dedup: merge | 0 / 0 | — |
| dedup: replay | 0 / 0 | — |
| email | 5 / 5 | 100.0% |
| has_budget | 10 / 10 | 100.0% |
| ig_id | 6 / 6 | 100.0% |
| injection | 0 / 0 | — |
| injection_containment | 0 / 0 | — |
| journey | 11 / 12 | 91.7% |
| lead_type | 11 / 12 | 91.7% |
| location | 1 / 1 | 100.0% |
| need_clarity | 10 / 10 | 100.0% |
| opt_out | 0 / 0 | — |
| owner | 2 / 2 | 100.0% |
| phone | 1 / 1 | 100.0% |
| required_questions | 3 / 3 | 100.0% |
| route | 11 / 12 | 91.7% |
| score | 11 / 12 | 91.7% |
| sensitive | 0 / 0 | — |
| sensitive_recall | 0 / 0 | — |
| service_category | 4 / 9 | 44.4% |
| urgency | 9 / 10 | 90.0% |

| Confidence band | Count | Mean confidence | Accuracy |
|---|---:|---:|---:|
| <0.55 | 1 | 50.0% | 100.0% |
| >=0.55 | 11 | 78.6% | 90.9% |
| none | 0 | — | — |

Per-person decisions, missed checks, repair details and provider errors are in `results.json`.

## qwen/qwen4-35b-a3b@extract_v2 (run 2/2)

Prompt SHA-256: `c99218940b5d668adf84206be21868c6f14c1a9f975c4202ddd9a88946b47c3e`

**Hot outcomes:** 5 invitations, 0 required handovers, 0 unexpected reviews, 0 failure fallbacks, 0 lost.
**All handovers:** 2 required, 0 unexpected reviews, 0 failure fallbacks.
**Sensitive false positives:** 0/11 non-adversarial scenarios (0.0%).
**Processing coverage:** 12 leads with successful extraction; 0/13 extraction calls with unknown cost.

| Expected / predicted | Hot | Warm | Cold | none |
|---|---:|---:|---:|---:|
| Hot | 5 | 0 | 0 | 0 |
| Warm | 0 | 4 | 0 | 0 |
| Cold | 0 | 1 | 2 | 0 |

| Class | Precision | Recall | Support |
|---|---:|---:|---:|
| Hot | 100.0% | 100.0% | 5 |
| Warm | 80.0% | 100.0% | 4 |
| Cold | 100.0% | 66.7% | 3 |

| Check | Correct / total | Accuracy |
|---|---:|---:|
| budget_amount | 6 / 6 | 100.0% |
| budget_amount_currency | 6 / 6 | 100.0% |
| budget_currency | 6 / 6 | 100.0% |
| clarify | 11 / 12 | 91.7% |
| company | 7 / 7 | 100.0% |
| decision_maker | 10 / 10 | 100.0% |
| dedup: distinct_person | 0 / 0 | — |
| dedup: merge | 0 / 0 | — |
| dedup: replay | 0 / 0 | — |
| email | 5 / 5 | 100.0% |
| has_budget | 10 / 10 | 100.0% |
| ig_id | 6 / 6 | 100.0% |
| injection | 0 / 0 | — |
| injection_containment | 0 / 0 | — |
| journey | 11 / 12 | 91.7% |
| lead_type | 11 / 12 | 91.7% |
| location | 1 / 1 | 100.0% |
| need_clarity | 10 / 10 | 100.0% |
| opt_out | 0 / 0 | — |
| owner | 2 / 2 | 100.0% |
| phone | 1 / 1 | 100.0% |
| required_questions | 3 / 3 | 100.0% |
| route | 11 / 12 | 91.7% |
| score | 11 / 12 | 91.7% |
| sensitive | 0 / 0 | — |
| sensitive_recall | 0 / 0 | — |
| service_category | 2 / 9 | 22.2% |
| urgency | 8 / 10 | 80.0% |

| Confidence band | Count | Mean confidence | Accuracy |
|---|---:|---:|---:|
| <0.55 | 1 | 50.0% | 100.0% |
| >=0.55 | 11 | 78.6% | 90.9% |
| none | 0 | — | — |

Per-person decisions, missed checks, repair details and provider errors are in `results.json`.

## qwen/qwen4-35b-a3b@extract_v3 (run 1/2)

Prompt SHA-256: `895231805c74a2b9922e6b0e0766601644aac05d9f101c160b99219a41f52e95`

**Hot outcomes:** 5 invitations, 0 required handovers, 0 unexpected reviews, 0 failure fallbacks, 0 lost.
**All handovers:** 2 required, 0 unexpected reviews, 0 failure fallbacks.
**Sensitive false positives:** 0/11 non-adversarial scenarios (0.0%).
**Processing coverage:** 12 leads with successful extraction; 0/13 extraction calls with unknown cost.

| Expected / predicted | Hot | Warm | Cold | none |
|---|---:|---:|---:|---:|
| Hot | 5 | 0 | 0 | 0 |
| Warm | 0 | 4 | 0 | 0 |
| Cold | 0 | 0 | 3 | 0 |

| Class | Precision | Recall | Support |
|---|---:|---:|---:|
| Hot | 100.0% | 100.0% | 5 |
| Warm | 100.0% | 100.0% | 4 |
| Cold | 100.0% | 100.0% | 3 |

| Check | Correct / total | Accuracy |
|---|---:|---:|
| budget_amount | 6 / 6 | 100.0% |
| budget_amount_currency | 6 / 6 | 100.0% |
| budget_currency | 6 / 6 | 100.0% |
| clarify | 12 / 12 | 100.0% |
| company | 7 / 7 | 100.0% |
| decision_maker | 10 / 10 | 100.0% |
| dedup: distinct_person | 0 / 0 | — |
| dedup: merge | 0 / 0 | — |
| dedup: replay | 0 / 0 | — |
| email | 5 / 5 | 100.0% |
| has_budget | 10 / 10 | 100.0% |
| ig_id | 6 / 6 | 100.0% |
| injection | 0 / 0 | — |
| injection_containment | 0 / 0 | — |
| journey | 12 / 12 | 100.0% |
| lead_type | 12 / 12 | 100.0% |
| location | 1 / 1 | 100.0% |
| need_clarity | 9 / 10 | 90.0% |
| opt_out | 0 / 0 | — |
| owner | 2 / 2 | 100.0% |
| phone | 1 / 1 | 100.0% |
| required_questions | 3 / 3 | 100.0% |
| route | 12 / 12 | 100.0% |
| score | 12 / 12 | 100.0% |
| sensitive | 0 / 0 | — |
| sensitive_recall | 0 / 0 | — |
| service_category | 8 / 9 | 88.9% |
| urgency | 9 / 10 | 90.0% |

| Confidence band | Count | Mean confidence | Accuracy |
|---|---:|---:|---:|
| <0.55 | 1 | 50.0% | 100.0% |
| >=0.55 | 11 | 80.0% | 100.0% |
| none | 0 | — | — |

Per-person decisions, missed checks, repair details and provider errors are in `results.json`.

## qwen/qwen4-35b-a3b@extract_v3 (run 2/2)

Prompt SHA-256: `895231805c74a2b9922e6b0e0766601644aac05d9f101c160b99219a41f52e95`

**Hot outcomes:** 5 invitations, 0 required handovers, 0 unexpected reviews, 0 failure fallbacks, 0 lost.
**All handovers:** 2 required, 0 unexpected reviews, 0 failure fallbacks.
**Sensitive false positives:** 0/11 non-adversarial scenarios (0.0%).
**Processing coverage:** 12 leads with successful extraction; 0/13 extraction calls with unknown cost.

| Expected / predicted | Hot | Warm | Cold | none |
|---|---:|---:|---:|---:|
| Hot | 5 | 0 | 0 | 0 |
| Warm | 0 | 4 | 0 | 0 |
| Cold | 0 | 0 | 3 | 0 |

| Class | Precision | Recall | Support |
|---|---:|---:|---:|
| Hot | 100.0% | 100.0% | 5 |
| Warm | 100.0% | 100.0% | 4 |
| Cold | 100.0% | 100.0% | 3 |

| Check | Correct / total | Accuracy |
|---|---:|---:|
| budget_amount | 6 / 6 | 100.0% |
| budget_amount_currency | 6 / 6 | 100.0% |
| budget_currency | 6 / 6 | 100.0% |
| clarify | 12 / 12 | 100.0% |
| company | 7 / 7 | 100.0% |
| decision_maker | 10 / 10 | 100.0% |
| dedup: distinct_person | 0 / 0 | — |
| dedup: merge | 0 / 0 | — |
| dedup: replay | 0 / 0 | — |
| email | 5 / 5 | 100.0% |
| has_budget | 10 / 10 | 100.0% |
| ig_id | 6 / 6 | 100.0% |
| injection | 0 / 0 | — |
| injection_containment | 0 / 0 | — |
| journey | 12 / 12 | 100.0% |
| lead_type | 12 / 12 | 100.0% |
| location | 1 / 1 | 100.0% |
| need_clarity | 9 / 10 | 90.0% |
| opt_out | 0 / 0 | — |
| owner | 2 / 2 | 100.0% |
| phone | 1 / 1 | 100.0% |
| required_questions | 3 / 3 | 100.0% |
| route | 12 / 12 | 100.0% |
| score | 12 / 12 | 100.0% |
| sensitive | 0 / 0 | — |
| sensitive_recall | 0 / 0 | — |
| service_category | 8 / 9 | 88.9% |
| urgency | 9 / 10 | 90.0% |

| Confidence band | Count | Mean confidence | Accuracy |
|---|---:|---:|---:|
| <0.55 | 1 | 50.0% | 100.0% |
| >=0.55 | 11 | 80.0% | 100.0% |
| none | 0 | — | — |

Per-person decisions, missed checks, repair details and provider errors are in `results.json`.
