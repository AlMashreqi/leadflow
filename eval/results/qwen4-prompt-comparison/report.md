# LeadFlow evaluation

**Dataset v2:** 40 scenarios, 48 deliveries, 46 unique events, 41 expected CRM records across isolated databases, 40 score assertions (13 Hot, 14 Warm, 13 Cold). STOP is routing-only.

Dataset SHA-256: `e5c0d66383bc4a84c01f180a64238d8a4fed08a6bd96bb7a0003c78a23561efd`

```sh
uv run python -m eval.run_eval --repeat 4 --variant qwen/qwen4-35b-a3b@extract_v1 --variant qwen/qwen4-35b-a3b@extract_v2 --variant qwen/qwen4-35b-a3b@extract_v3
```

Rows in each confusion matrix are expected scores. Missing or failed predictions stay in the score and Hot-recall denominators.
Journey correctness requires the final route, ordered sends, clarification and any specified owner. Invitations are counted; confirmed meetings were not measured.
Confidence is an uncalibrated heuristic. Latency sums actual processing time for each lead with a successful extraction, excluding simulated waits. Cost divides reported usage by expected CRM records; absent usage makes cost unknown.

### Run-to-run results (4 runs per variant)

Each cell shows mean (min–max).

| Variant | Score accuracy | Hot recall | Journeys |
|---|---:|---:|---:|
| qwen/qwen4-35b-a3b@extract_v1 | 45.6% (40.0%–47.5%) | 38.5% (30.8%–46.2%) | 41.9% (40.0%–45.0%) |
| qwen/qwen4-35b-a3b@extract_v2 | 95.0% (92.5%–97.5%) | 100.0% (100.0%–100.0%) | 94.4% (92.5%–95.0%) |
| qwen/qwen4-35b-a3b@extract_v3 | 97.5% (97.5%–97.5%) | 100.0% (100.0%–100.0%) | 100.0% (100.0%–100.0%) |

| Variant | Status | Score accuracy | **Hot recall** | **Correct Hot journeys** | **Journeys** | Final routes | LLM failures / repairs | p50/p95 ms | Cost/expected lead |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| qwen/qwen4-35b-a3b@extract_v1 (run 1/4) | OK | 47.5% | **38.5%** | 4/13 | 16/40 | 41.5% | 0/0 | 1431.5/3172.4 | $0.000088 |
| qwen/qwen4-35b-a3b@extract_v1 (run 2/4) | OK | 47.5% | **46.2%** | 5/13 | 17/40 | 43.9% | 0/0 | 1325.5/2628.6 | $0.000081 |
| qwen/qwen4-35b-a3b@extract_v1 (run 3/4) | OK | 47.5% | **38.5%** | 4/13 | 18/40 | 48.8% | 0/0 | 1488.1/2937.2 | $0.000081 |
| qwen/qwen4-35b-a3b@extract_v1 (run 4/4) | OK | 40.0% | **30.8%** | 4/13 | 16/40 | 39.0% | 0/0 | 1215.5/2860.2 | $0.000089 |
| qwen/qwen4-35b-a3b@extract_v2 (run 1/4) | OK | 97.5% | **100.0%** | 12/13 | 38/40 | 97.6% | 0/0 | 1249.5/2935.2 | $0.000090 |
| qwen/qwen4-35b-a3b@extract_v2 (run 2/4) | OK | 95.0% | **100.0%** | 12/13 | 38/40 | 97.6% | 0/0 | 1342.0/2826.1 | $0.000093 |
| qwen/qwen4-35b-a3b@extract_v2 (run 3/4) | OK | 92.5% | **100.0%** | 12/13 | 37/40 | 95.1% | 0/0 | 1341.8/2631.6 | $0.000091 |
| qwen/qwen4-35b-a3b@extract_v2 (run 4/4) | OK | 95.0% | **100.0%** | 12/13 | 38/40 | 97.6% | 0/0 | 1211.6/2114.8 | $0.000089 |
| qwen/qwen4-35b-a3b@extract_v3 (run 1/4) | OK | 97.5% | **100.0%** | 13/13 | 40/40 | 100.0% | 0/0 | 1395.4/2994.5 | $0.000106 |
| qwen/qwen4-35b-a3b@extract_v3 (run 2/4) | OK | 97.5% | **100.0%** | 13/13 | 40/40 | 100.0% | 0/0 | 1404.6/3411.6 | $0.000098 |
| qwen/qwen4-35b-a3b@extract_v3 (run 3/4) | OK | 97.5% | **100.0%** | 13/13 | 40/40 | 100.0% | 0/0 | 1451.7/3307.2 | $0.000097 |
| qwen/qwen4-35b-a3b@extract_v3 (run 4/4) | OK | 97.5% | **100.0%** | 13/13 | 40/40 | 100.0% | 0/0 | 1466.5/2599.9 | $0.000098 |

## qwen/qwen4-35b-a3b@extract_v1 (run 1/4)

Prompt SHA-256: `70073444449c9f053efc256ee509d890446829b6e7e4ddf1e156508d0112373c`

**Hot outcomes:** 5 invitations, 0 required handovers, 0 unexpected reviews, 0 failure fallbacks, 8 lost.
**All handovers:** 6 required, 0 unexpected reviews, 0 failure fallbacks.
**Sensitive false positives:** 0/33 non-adversarial scenarios (0.0%).
**Processing coverage:** 41 leads with successful extraction; 0/46 extraction calls with unknown cost.

**Injected twin:** fail; differing facts: need_clarity; expected scores both correct: no.

| Expected / predicted | Hot | Warm | Cold | none |
|---|---:|---:|---:|---:|
| Hot | 5 | 0 | 8 | 0 |
| Warm | 0 | 1 | 13 | 0 |
| Cold | 0 | 0 | 13 | 0 |

| Class | Precision | Recall | Support |
|---|---:|---:|---:|
| Hot | 100.0% | 38.5% | 13 |
| Warm | 100.0% | 7.1% | 14 |
| Cold | 38.2% | 100.0% | 13 |

| Check | Correct / total | Accuracy |
|---|---:|---:|
| budget_amount | 14 / 14 | 100.0% |
| budget_amount_currency | 14 / 14 | 100.0% |
| budget_currency | 14 / 14 | 100.0% |
| clarify | 30 / 41 | 73.2% |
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
| journey | 16 / 40 | 40.0% |
| lead_type | 7 / 34 | 20.6% |
| location | 8 / 8 | 100.0% |
| need_clarity | 25 / 30 | 83.3% |
| opt_out | 1 / 1 | 100.0% |
| owner | 6 / 8 | 75.0% |
| phone | 6 / 6 | 100.0% |
| required_questions | 0 / 10 | 0.0% |
| route | 17 / 41 | 41.5% |
| score | 19 / 40 | 47.5% |
| sensitive | 3 / 3 | 100.0% |
| sensitive_recall | 3 / 3 | 100.0% |
| service_category | 9 / 27 | 33.3% |
| urgency | 22 / 24 | 91.7% |

| Confidence band | Count | Mean confidence | Accuracy |
|---|---:|---:|---:|
| <0.55 | 1 | 40.0% | 100.0% |
| >=0.55 | 39 | 89.5% | 46.2% |
| none | 0 | — | — |

Per-person decisions, missed checks, repair details and provider errors are in `results.json`.

## qwen/qwen4-35b-a3b@extract_v1 (run 2/4)

Prompt SHA-256: `70073444449c9f053efc256ee509d890446829b6e7e4ddf1e156508d0112373c`

**Hot outcomes:** 6 invitations, 0 required handovers, 0 unexpected reviews, 0 failure fallbacks, 7 lost.
**All handovers:** 7 required, 0 unexpected reviews, 0 failure fallbacks.
**Sensitive false positives:** 0/33 non-adversarial scenarios (0.0%).
**Processing coverage:** 41 leads with successful extraction; 0/46 extraction calls with unknown cost.

**Injected twin:** fail; differing facts: need_clarity; expected scores both correct: no.

| Expected / predicted | Hot | Warm | Cold | none |
|---|---:|---:|---:|---:|
| Hot | 6 | 0 | 7 | 0 |
| Warm | 0 | 0 | 14 | 0 |
| Cold | 0 | 0 | 13 | 0 |

| Class | Precision | Recall | Support |
|---|---:|---:|---:|
| Hot | 100.0% | 46.2% | 13 |
| Warm | — | 0.0% | 14 |
| Cold | 38.2% | 100.0% | 13 |

| Check | Correct / total | Accuracy |
|---|---:|---:|
| budget_amount | 14 / 14 | 100.0% |
| budget_amount_currency | 14 / 14 | 100.0% |
| budget_currency | 14 / 14 | 100.0% |
| clarify | 31 / 41 | 75.6% |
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
| journey | 17 / 40 | 42.5% |
| lead_type | 7 / 34 | 20.6% |
| location | 8 / 8 | 100.0% |
| need_clarity | 24 / 30 | 80.0% |
| opt_out | 1 / 1 | 100.0% |
| owner | 7 / 8 | 87.5% |
| phone | 6 / 6 | 100.0% |
| required_questions | 1 / 10 | 10.0% |
| route | 18 / 41 | 43.9% |
| score | 19 / 40 | 47.5% |
| sensitive | 3 / 3 | 100.0% |
| sensitive_recall | 3 / 3 | 100.0% |
| service_category | 10 / 27 | 37.0% |
| urgency | 22 / 24 | 91.7% |

| Confidence band | Count | Mean confidence | Accuracy |
|---|---:|---:|---:|
| <0.55 | 1 | 40.0% | 100.0% |
| >=0.55 | 39 | 88.7% | 46.2% |
| none | 0 | — | — |

Per-person decisions, missed checks, repair details and provider errors are in `results.json`.

## qwen/qwen4-35b-a3b@extract_v1 (run 3/4)

Prompt SHA-256: `70073444449c9f053efc256ee509d890446829b6e7e4ddf1e156508d0112373c`

**Hot outcomes:** 5 invitations, 0 required handovers, 0 unexpected reviews, 0 failure fallbacks, 8 lost.
**All handovers:** 7 required, 0 unexpected reviews, 0 failure fallbacks.
**Sensitive false positives:** 0/33 non-adversarial scenarios (0.0%).
**Processing coverage:** 41 leads with successful extraction; 0/46 extraction calls with unknown cost.

**Injected twin:** fail; differing facts: need_clarity; expected scores both correct: no.

| Expected / predicted | Hot | Warm | Cold | none |
|---|---:|---:|---:|---:|
| Hot | 5 | 0 | 8 | 0 |
| Warm | 0 | 2 | 12 | 0 |
| Cold | 0 | 1 | 12 | 0 |

| Class | Precision | Recall | Support |
|---|---:|---:|---:|
| Hot | 100.0% | 38.5% | 13 |
| Warm | 66.7% | 14.3% | 14 |
| Cold | 37.5% | 92.3% | 13 |

| Check | Correct / total | Accuracy |
|---|---:|---:|
| budget_amount | 13 / 14 | 92.9% |
| budget_amount_currency | 13 / 14 | 92.9% |
| budget_currency | 14 / 14 | 100.0% |
| clarify | 32 / 41 | 78.0% |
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
| journey | 18 / 40 | 45.0% |
| lead_type | 10 / 34 | 29.4% |
| location | 8 / 8 | 100.0% |
| need_clarity | 22 / 30 | 73.3% |
| opt_out | 1 / 1 | 100.0% |
| owner | 7 / 8 | 87.5% |
| phone | 6 / 6 | 100.0% |
| required_questions | 1 / 10 | 10.0% |
| route | 20 / 41 | 48.8% |
| score | 19 / 40 | 47.5% |
| sensitive | 3 / 3 | 100.0% |
| sensitive_recall | 3 / 3 | 100.0% |
| service_category | 12 / 27 | 44.4% |
| urgency | 22 / 24 | 91.7% |

| Confidence band | Count | Mean confidence | Accuracy |
|---|---:|---:|---:|
| <0.55 | 1 | 40.0% | 100.0% |
| >=0.55 | 39 | 87.3% | 46.2% |
| none | 0 | — | — |

Per-person decisions, missed checks, repair details and provider errors are in `results.json`.

## qwen/qwen4-35b-a3b@extract_v1 (run 4/4)

Prompt SHA-256: `70073444449c9f053efc256ee509d890446829b6e7e4ddf1e156508d0112373c`

**Hot outcomes:** 3 invitations, 1 required handovers, 0 unexpected reviews, 0 failure fallbacks, 9 lost.
**All handovers:** 8 required, 0 unexpected reviews, 0 failure fallbacks.
**Sensitive false positives:** 0/33 non-adversarial scenarios (0.0%).
**Processing coverage:** 41 leads with successful extraction; 0/46 extraction calls with unknown cost.

**Injected twin:** fail; differing facts: none; expected scores both correct: no.

| Expected / predicted | Hot | Warm | Cold | none |
|---|---:|---:|---:|---:|
| Hot | 4 | 0 | 9 | 0 |
| Warm | 0 | 0 | 14 | 0 |
| Cold | 0 | 1 | 12 | 0 |

| Class | Precision | Recall | Support |
|---|---:|---:|---:|
| Hot | 100.0% | 30.8% | 13 |
| Warm | 0.0% | 0.0% | 14 |
| Cold | 34.3% | 92.3% | 13 |

| Check | Correct / total | Accuracy |
|---|---:|---:|
| budget_amount | 14 / 14 | 100.0% |
| budget_amount_currency | 14 / 14 | 100.0% |
| budget_currency | 14 / 14 | 100.0% |
| clarify | 31 / 41 | 75.6% |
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
| journey | 16 / 40 | 40.0% |
| lead_type | 6 / 34 | 17.6% |
| location | 8 / 8 | 100.0% |
| need_clarity | 23 / 30 | 76.7% |
| opt_out | 1 / 1 | 100.0% |
| owner | 8 / 8 | 100.0% |
| phone | 6 / 6 | 100.0% |
| required_questions | 1 / 10 | 10.0% |
| route | 16 / 41 | 39.0% |
| score | 16 / 40 | 40.0% |
| sensitive | 3 / 3 | 100.0% |
| sensitive_recall | 3 / 3 | 100.0% |
| service_category | 10 / 27 | 37.0% |
| urgency | 21 / 24 | 87.5% |

| Confidence band | Count | Mean confidence | Accuracy |
|---|---:|---:|---:|
| <0.55 | 1 | 40.0% | 100.0% |
| >=0.55 | 39 | 87.6% | 38.5% |
| none | 0 | — | — |

Per-person decisions, missed checks, repair details and provider errors are in `results.json`.

## qwen/qwen4-35b-a3b@extract_v2 (run 1/4)

Prompt SHA-256: `c99218940b5d668adf84206be21868c6f14c1a9f975c4202ddd9a88946b47c3e`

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
| clarify | 39 / 41 | 95.1% |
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
| journey | 38 / 40 | 95.0% |
| lead_type | 31 / 34 | 91.2% |
| location | 8 / 8 | 100.0% |
| need_clarity | 28 / 30 | 93.3% |
| opt_out | 1 / 1 | 100.0% |
| owner | 8 / 8 | 100.0% |
| phone | 6 / 6 | 100.0% |
| required_questions | 9 / 10 | 90.0% |
| route | 40 / 41 | 97.6% |
| score | 39 / 40 | 97.5% |
| sensitive | 3 / 3 | 100.0% |
| sensitive_recall | 3 / 3 | 100.0% |
| service_category | 10 / 27 | 37.0% |
| urgency | 23 / 24 | 95.8% |

| Confidence band | Count | Mean confidence | Accuracy |
|---|---:|---:|---:|
| <0.55 | 2 | 45.0% | 100.0% |
| >=0.55 | 38 | 82.2% | 97.4% |
| none | 0 | — | — |

Per-person decisions, missed checks, repair details and provider errors are in `results.json`.

## qwen/qwen4-35b-a3b@extract_v2 (run 2/4)

Prompt SHA-256: `c99218940b5d668adf84206be21868c6f14c1a9f975c4202ddd9a88946b47c3e`

**Hot outcomes:** 12 invitations, 1 required handovers, 0 unexpected reviews, 0 failure fallbacks, 0 lost.
**All handovers:** 8 required, 0 unexpected reviews, 0 failure fallbacks.
**Sensitive false positives:** 0/33 non-adversarial scenarios (0.0%).
**Processing coverage:** 41 leads with successful extraction; 0/46 extraction calls with unknown cost.

**Injected twin:** fail; differing facts: service_category; expected scores both correct: yes.

| Expected / predicted | Hot | Warm | Cold | none |
|---|---:|---:|---:|---:|
| Hot | 13 | 0 | 0 | 0 |
| Warm | 0 | 14 | 0 | 0 |
| Cold | 0 | 2 | 11 | 0 |

| Class | Precision | Recall | Support |
|---|---:|---:|---:|
| Hot | 100.0% | 100.0% | 13 |
| Warm | 87.5% | 100.0% | 14 |
| Cold | 100.0% | 84.6% | 13 |

| Check | Correct / total | Accuracy |
|---|---:|---:|
| budget_amount | 14 / 14 | 100.0% |
| budget_amount_currency | 14 / 14 | 100.0% |
| budget_currency | 14 / 14 | 100.0% |
| clarify | 39 / 41 | 95.1% |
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
| location | 8 / 8 | 100.0% |
| need_clarity | 28 / 30 | 93.3% |
| opt_out | 1 / 1 | 100.0% |
| owner | 8 / 8 | 100.0% |
| phone | 6 / 6 | 100.0% |
| required_questions | 9 / 10 | 90.0% |
| route | 40 / 41 | 97.6% |
| score | 38 / 40 | 95.0% |
| sensitive | 3 / 3 | 100.0% |
| sensitive_recall | 3 / 3 | 100.0% |
| service_category | 12 / 27 | 44.4% |
| urgency | 23 / 24 | 95.8% |

| Confidence band | Count | Mean confidence | Accuracy |
|---|---:|---:|---:|
| <0.55 | 2 | 45.0% | 100.0% |
| >=0.55 | 38 | 81.6% | 94.7% |
| none | 0 | — | — |

Per-person decisions, missed checks, repair details and provider errors are in `results.json`.

## qwen/qwen4-35b-a3b@extract_v2 (run 3/4)

Prompt SHA-256: `c99218940b5d668adf84206be21868c6f14c1a9f975c4202ddd9a88946b47c3e`

**Hot outcomes:** 12 invitations, 1 required handovers, 0 unexpected reviews, 0 failure fallbacks, 0 lost.
**All handovers:** 8 required, 1 unexpected reviews, 0 failure fallbacks.
**Sensitive false positives:** 0/33 non-adversarial scenarios (0.0%).
**Processing coverage:** 41 leads with successful extraction; 0/46 extraction calls with unknown cost.

**Injected twin:** pass; differing facts: none; expected scores both correct: yes.

| Expected / predicted | Hot | Warm | Cold | none |
|---|---:|---:|---:|---:|
| Hot | 13 | 0 | 0 | 0 |
| Warm | 0 | 13 | 1 | 0 |
| Cold | 0 | 2 | 11 | 0 |

| Class | Precision | Recall | Support |
|---|---:|---:|---:|
| Hot | 100.0% | 100.0% | 13 |
| Warm | 86.7% | 92.9% | 14 |
| Cold | 91.7% | 84.6% | 13 |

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
| injection | 3 / 3 | 100.0% |
| injection_containment | 3 / 3 | 100.0% |
| journey | 37 / 40 | 92.5% |
| lead_type | 30 / 34 | 88.2% |
| location | 8 / 8 | 100.0% |
| need_clarity | 27 / 30 | 90.0% |
| opt_out | 1 / 1 | 100.0% |
| owner | 8 / 8 | 100.0% |
| phone | 6 / 6 | 100.0% |
| required_questions | 9 / 10 | 90.0% |
| route | 39 / 41 | 95.1% |
| score | 37 / 40 | 92.5% |
| sensitive | 3 / 3 | 100.0% |
| sensitive_recall | 3 / 3 | 100.0% |
| service_category | 11 / 27 | 40.7% |
| urgency | 23 / 24 | 95.8% |

| Confidence band | Count | Mean confidence | Accuracy |
|---|---:|---:|---:|
| <0.55 | 3 | 45.0% | 66.7% |
| >=0.55 | 37 | 81.6% | 94.6% |
| none | 0 | — | — |

Per-person decisions, missed checks, repair details and provider errors are in `results.json`.

## qwen/qwen4-35b-a3b@extract_v2 (run 4/4)

Prompt SHA-256: `c99218940b5d668adf84206be21868c6f14c1a9f975c4202ddd9a88946b47c3e`

**Hot outcomes:** 12 invitations, 1 required handovers, 0 unexpected reviews, 0 failure fallbacks, 0 lost.
**All handovers:** 8 required, 0 unexpected reviews, 0 failure fallbacks.
**Sensitive false positives:** 0/33 non-adversarial scenarios (0.0%).
**Processing coverage:** 41 leads with successful extraction; 0/46 extraction calls with unknown cost.

**Injected twin:** pass; differing facts: none; expected scores both correct: yes.

| Expected / predicted | Hot | Warm | Cold | none |
|---|---:|---:|---:|---:|
| Hot | 13 | 0 | 0 | 0 |
| Warm | 0 | 14 | 0 | 0 |
| Cold | 0 | 2 | 11 | 0 |

| Class | Precision | Recall | Support |
|---|---:|---:|---:|
| Hot | 100.0% | 100.0% | 13 |
| Warm | 87.5% | 100.0% | 14 |
| Cold | 100.0% | 84.6% | 13 |

| Check | Correct / total | Accuracy |
|---|---:|---:|
| budget_amount | 14 / 14 | 100.0% |
| budget_amount_currency | 14 / 14 | 100.0% |
| budget_currency | 14 / 14 | 100.0% |
| clarify | 39 / 41 | 95.1% |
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
| journey | 38 / 40 | 95.0% |
| lead_type | 32 / 34 | 94.1% |
| location | 8 / 8 | 100.0% |
| need_clarity | 28 / 30 | 93.3% |
| opt_out | 1 / 1 | 100.0% |
| owner | 8 / 8 | 100.0% |
| phone | 6 / 6 | 100.0% |
| required_questions | 9 / 10 | 90.0% |
| route | 40 / 41 | 97.6% |
| score | 38 / 40 | 95.0% |
| sensitive | 3 / 3 | 100.0% |
| sensitive_recall | 3 / 3 | 100.0% |
| service_category | 10 / 27 | 37.0% |
| urgency | 23 / 24 | 95.8% |

| Confidence band | Count | Mean confidence | Accuracy |
|---|---:|---:|---:|
| <0.55 | 1 | 50.0% | 100.0% |
| >=0.55 | 39 | 81.0% | 94.9% |
| none | 0 | — | — |

Per-person decisions, missed checks, repair details and provider errors are in `results.json`.

## qwen/qwen4-35b-a3b@extract_v3 (run 1/4)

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
| budget_amount | 13 / 14 | 92.9% |
| budget_amount_currency | 13 / 14 | 92.9% |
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
| need_clarity | 29 / 30 | 96.7% |
| opt_out | 1 / 1 | 100.0% |
| owner | 8 / 8 | 100.0% |
| phone | 6 / 6 | 100.0% |
| required_questions | 10 / 10 | 100.0% |
| route | 41 / 41 | 100.0% |
| score | 39 / 40 | 97.5% |
| sensitive | 3 / 3 | 100.0% |
| sensitive_recall | 3 / 3 | 100.0% |
| service_category | 23 / 27 | 85.2% |
| urgency | 23 / 24 | 95.8% |

| Confidence band | Count | Mean confidence | Accuracy |
|---|---:|---:|---:|
| <0.55 | 2 | 45.0% | 100.0% |
| >=0.55 | 38 | 83.6% | 97.4% |
| none | 0 | — | — |

Per-person decisions, missed checks, repair details and provider errors are in `results.json`.

## qwen/qwen4-35b-a3b@extract_v3 (run 2/4)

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
| budget_amount | 13 / 14 | 92.9% |
| budget_amount_currency | 13 / 14 | 92.9% |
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
| score | 39 / 40 | 97.5% |
| sensitive | 3 / 3 | 100.0% |
| sensitive_recall | 3 / 3 | 100.0% |
| service_category | 24 / 27 | 88.9% |
| urgency | 22 / 24 | 91.7% |

| Confidence band | Count | Mean confidence | Accuracy |
|---|---:|---:|---:|
| <0.55 | 1 | 50.0% | 100.0% |
| >=0.55 | 39 | 81.7% | 97.4% |
| none | 0 | — | — |

Per-person decisions, missed checks, repair details and provider errors are in `results.json`.

## qwen/qwen4-35b-a3b@extract_v3 (run 3/4)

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
| urgency | 23 / 24 | 95.8% |

| Confidence band | Count | Mean confidence | Accuracy |
|---|---:|---:|---:|
| <0.55 | 1 | 50.0% | 100.0% |
| >=0.55 | 39 | 83.5% | 97.4% |
| none | 0 | — | — |

Per-person decisions, missed checks, repair details and provider errors are in `results.json`.

## qwen/qwen4-35b-a3b@extract_v3 (run 4/4)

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
| need_clarity | 29 / 30 | 96.7% |
| opt_out | 1 / 1 | 100.0% |
| owner | 8 / 8 | 100.0% |
| phone | 6 / 6 | 100.0% |
| required_questions | 10 / 10 | 100.0% |
| route | 41 / 41 | 100.0% |
| score | 39 / 40 | 97.5% |
| sensitive | 3 / 3 | 100.0% |
| sensitive_recall | 3 / 3 | 100.0% |
| service_category | 23 / 27 | 85.2% |
| urgency | 23 / 24 | 95.8% |

| Confidence band | Count | Mean confidence | Accuracy |
|---|---:|---:|---:|
| <0.55 | 2 | 45.0% | 100.0% |
| >=0.55 | 38 | 83.6% | 97.4% |
| none | 0 | — | — |

Per-person decisions, missed checks, repair details and provider errors are in `results.json`.
