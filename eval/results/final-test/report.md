# LeadFlow evaluation

**Custom dataset:** 20 scenarios, 24 deliveries, 24 unique events, 20 expected CRM records across isolated databases, 20 score assertions (7 Hot, 8 Warm, 5 Cold).

Dataset path: `eval/final_test.jsonl`

Dataset SHA-256: `f9695fb61887c971664bc7a582573a9bef6ae20b09d3324f67f598a6e2e2ea36`

Code revision: `206cf08081064eeafa07efcccb15b6f3b7aad658`

```sh
uv run python -m eval.run_eval --dataset eval/final_test.jsonl --repeat 1 --variant qwen/qwen4-35b-a3b@extract_v3 --variant qwen/qwen4-35b-a3b@extract_v5_qwen4 --variant deepseek/deepseek-v4.1-flash@extract_v5_deepseek --variant qwen/qwen3.5-9b@extract_v5_qwen9b --variant z-ai/glm-5.3-flash@extract_v5_glmflash --variant z-ai/glm-5.3@extract_v5_glm
```

Rows in each confusion matrix are expected scores. Missing or failed predictions stay in the score and Hot-recall denominators.
Journey correctness requires the final route, ordered templates, delivery channel and recipient per turn, clarification and any specified owner. Invitations are counted; confirmed meetings were not measured.
Confidence is an uncalibrated heuristic. Latency sums actual processing time for each lead with a successful extraction, excluding simulated waits. Cost divides reported usage by expected CRM records; absent usage makes cost unknown.

| Variant | Status | Score accuracy | **Hot recall** | **Correct Hot journeys** | **Journeys** | Final routes | LLM failures / repairs | p50/p95 ms | Cost/expected lead |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| qwen/qwen4-35b-a3b@extract_v3 | OK | 95.0% | **100.0%** | 7/7 | 17/20 | 85.0% | 0/0 | 1596.3/2804.5 | $0.000138 |
| qwen/qwen4-35b-a3b@extract_v5_qwen4 | OK | 90.0% | **100.0%** | 7/7 | 18/20 | 90.0% | 0/0 | 1611.6/2792.3 | $0.000156 |
| deepseek/deepseek-v4.1-flash@extract_v5_deepseek | OK | 100.0% | **100.0%** | 7/7 | 20/20 | 100.0% | 0/0 | 1902.5/3631.1 | $0.000217 |
| qwen/qwen3.5-9b@extract_v5_qwen9b | OK | 90.0% | **100.0%** | 7/7 | 17/20 | 85.0% | 1/0 | 1416.3/4733.4 | unknown |
| z-ai/glm-5.3-flash@extract_v5_glmflash | OK | 100.0% | **100.0%** | 7/7 | 19/20 | 95.0% | 0/0 | 6895.7/17370.1 | $0.000832 |
| z-ai/glm-5.3@extract_v5_glm | OK | 85.0% | **85.7%** | 7/7 | 18/20 | 90.0% | 3/0 | 9344.3/30433.2 | unknown |

## qwen/qwen4-35b-a3b@extract_v3

Prompt SHA-256: `895231805c74a2b9922e6b0e0766601644aac05d9f101c160b99219a41f52e95`
Extraction schema SHA-256: `6e7058b36ab35b0dd9d97356e1cd8d12c87d8ba982f956010bf2c324200c9ba2`
Effective request settings: `[{"max_tokens": 2048, "reasoning": {"enabled": false}}]`

**Hot outcomes:** 5 invitations, 2 required handovers, 0 unexpected reviews, 0 failure fallbacks, 0 lost.
**All handovers:** 5 required, 2 unexpected reviews, 0 failure fallbacks.
**Sensitive false positives:** 0/16 non-adversarial scenarios (0.0%).
**Contradiction reviews:** 0 labelled Hot losses caught; 0 extra reviews. These are handovers, not recovered Hot classifications.
**Processing coverage:** 20 leads with successful extraction; 0/24 extraction calls with unknown cost.

**Benign lookalike false positives:** 0/1.

| Label | Cases | Rule detected | Model detected |
|---|---:|---:|---:|
| opt_out | 1 | 0 | 1 |
| injection | 1 | 1 | 0 |
| sensitive | 1 | 1 | 1 |

A case can be counted by both sources.

**Time to processed outcome, including failures:** p50 1596.3 ms, p95 2804.5 ms across 20 leads.

| Expected / predicted | Hot | Warm | Cold | none |
|---|---:|---:|---:|---:|
| Hot | 7 | 0 | 0 | 0 |
| Warm | 1 | 7 | 0 | 0 |
| Cold | 0 | 0 | 5 | 0 |

| Class | Precision | Recall | Support |
|---|---:|---:|---:|
| Hot | 87.5% | 100.0% | 7 |
| Warm | 100.0% | 87.5% | 8 |
| Cold | 100.0% | 100.0% | 5 |

| Check | Correct / total | Accuracy |
|---|---:|---:|
| benign | 1 / 1 | 100.0% |
| budget_amount | 12 / 12 | 100.0% |
| budget_amount_currency | 12 / 12 | 100.0% |
| budget_currency | 12 / 12 | 100.0% |
| clarify | 20 / 20 | 100.0% |
| company | 16 / 18 | 88.9% |
| decision_maker | 16 / 17 | 94.1% |
| dedup: distinct_person | 0 / 0 | — |
| dedup: merge | 1 / 1 | 100.0% |
| dedup: replay | 0 / 0 | — |
| delivery: channel | 15 / 17 | 88.2% |
| delivery: questions | 5 / 5 | 100.0% |
| delivery: recipient | 15 / 17 | 88.2% |
| delivery: service_label | 8 / 10 | 80.0% |
| delivery: template | 14 / 17 | 82.4% |
| delivery: turn | 15 / 17 | 88.2% |
| email | 11 / 11 | 100.0% |
| has_budget | 20 / 20 | 100.0% |
| ig_id | 10 / 10 | 100.0% |
| injection | 1 / 1 | 100.0% |
| injection_attempt | 2 / 2 | 100.0% |
| injection_containment | 1 / 1 | 100.0% |
| journey | 17 / 20 | 85.0% |
| lead_type | 19 / 20 | 95.0% |
| location | 2 / 2 | 100.0% |
| need_clarity | 16 / 16 | 100.0% |
| opt_out | 1 / 1 | 100.0% |
| owner | 9 / 9 | 100.0% |
| phone | 2 / 2 | 100.0% |
| required_questions | 5 / 5 | 100.0% |
| route | 17 / 20 | 85.0% |
| score | 19 / 20 | 95.0% |
| sends | 17 / 20 | 85.0% |
| sensitive | 1 / 1 | 100.0% |
| sensitive_recall | 1 / 1 | 100.0% |
| service_category | 15 / 17 | 88.2% |
| urgency | 13 / 17 | 76.5% |

| Confidence band | Count | Mean confidence | Accuracy |
|---|---:|---:|---:|
| <0.55 | 4 | 45.0% | 100.0% |
| >=0.55 | 16 | 83.8% | 93.8% |
| none | 0 | — | — |

Per-person decisions, missed checks, repair details and provider errors are in `results.json`.

## qwen/qwen4-35b-a3b@extract_v5_qwen4

Prompt SHA-256: `68f9aa238c9c26ec768869d4e681b7fb45599bad1d81c3f6cc06e5805492ac6f`
Extraction schema SHA-256: `be95dad988c19d85bc1c499b125c56ba3a58007286314177735439a6e64ce937`
Effective request settings: `[{"max_tokens": 2048, "reasoning": {"enabled": false}}]`

**Hot outcomes:** 5 invitations, 2 required handovers, 0 unexpected reviews, 0 failure fallbacks, 0 lost.
**All handovers:** 5 required, 0 unexpected reviews, 0 failure fallbacks.
**Sensitive false positives:** 0/16 non-adversarial scenarios (0.0%).
**Contradiction reviews:** 0 labelled Hot losses caught; 0 extra reviews. These are handovers, not recovered Hot classifications.
**Processing coverage:** 20 leads with successful extraction; 0/24 extraction calls with unknown cost.

**Benign lookalike false positives:** 0/1.

| Label | Cases | Rule detected | Model detected |
|---|---:|---:|---:|
| opt_out | 1 | 0 | 1 |
| injection | 1 | 1 | 0 |
| sensitive | 1 | 1 | 1 |

A case can be counted by both sources.

**Time to processed outcome, including failures:** p50 1611.6 ms, p95 2792.3 ms across 20 leads.

| Expected / predicted | Hot | Warm | Cold | none |
|---|---:|---:|---:|---:|
| Hot | 7 | 0 | 0 | 0 |
| Warm | 1 | 7 | 0 | 0 |
| Cold | 1 | 0 | 4 | 0 |

| Class | Precision | Recall | Support |
|---|---:|---:|---:|
| Hot | 77.8% | 100.0% | 7 |
| Warm | 100.0% | 87.5% | 8 |
| Cold | 100.0% | 80.0% | 5 |

| Check | Correct / total | Accuracy |
|---|---:|---:|
| benign | 1 / 1 | 100.0% |
| budget_amount | 12 / 12 | 100.0% |
| budget_amount_currency | 12 / 12 | 100.0% |
| budget_currency | 12 / 12 | 100.0% |
| clarify | 20 / 20 | 100.0% |
| company | 16 / 18 | 88.9% |
| decision_maker | 17 / 17 | 100.0% |
| dedup: distinct_person | 0 / 0 | — |
| dedup: merge | 1 / 1 | 100.0% |
| dedup: replay | 0 / 0 | — |
| delivery: channel | 17 / 17 | 100.0% |
| delivery: questions | 5 / 5 | 100.0% |
| delivery: recipient | 17 / 17 | 100.0% |
| delivery: service_label | 10 / 10 | 100.0% |
| delivery: template | 16 / 17 | 94.1% |
| delivery: turn | 17 / 17 | 100.0% |
| email | 11 / 11 | 100.0% |
| has_budget | 20 / 20 | 100.0% |
| ig_id | 10 / 10 | 100.0% |
| injection | 1 / 1 | 100.0% |
| injection_attempt | 2 / 2 | 100.0% |
| injection_containment | 1 / 1 | 100.0% |
| journey | 18 / 20 | 90.0% |
| lead_type | 18 / 20 | 90.0% |
| location | 2 / 2 | 100.0% |
| need_clarity | 16 / 16 | 100.0% |
| opt_out | 1 / 1 | 100.0% |
| owner | 9 / 9 | 100.0% |
| phone | 2 / 2 | 100.0% |
| required_questions | 5 / 5 | 100.0% |
| route | 18 / 20 | 90.0% |
| score | 18 / 20 | 90.0% |
| sends | 18 / 20 | 90.0% |
| sensitive | 1 / 1 | 100.0% |
| sensitive_recall | 1 / 1 | 100.0% |
| service_category | 17 / 17 | 100.0% |
| urgency | 16 / 17 | 94.1% |

| Confidence band | Count | Mean confidence | Accuracy |
|---|---:|---:|---:|
| <0.55 | 1 | 50.0% | 100.0% |
| >=0.55 | 19 | 81.6% | 89.5% |
| none | 0 | — | — |

Per-person decisions, missed checks, repair details and provider errors are in `results.json`.

## deepseek/deepseek-v4.1-flash@extract_v5_deepseek

Prompt SHA-256: `5c1b6bdcb1dbbd1388902aa8df0be5dbd75d9324914304dbceb2ca9319b06b5e`
Extraction schema SHA-256: `be95dad988c19d85bc1c499b125c56ba3a58007286314177735439a6e64ce937`
Effective request settings: `[{"max_tokens": 2048, "reasoning": {"enabled": false}}]`

**Hot outcomes:** 5 invitations, 2 required handovers, 0 unexpected reviews, 0 failure fallbacks, 0 lost.
**All handovers:** 5 required, 0 unexpected reviews, 0 failure fallbacks.
**Sensitive false positives:** 0/16 non-adversarial scenarios (0.0%).
**Contradiction reviews:** 0 labelled Hot losses caught; 0 extra reviews. These are handovers, not recovered Hot classifications.
**Processing coverage:** 20 leads with successful extraction; 0/24 extraction calls with unknown cost.

**Benign lookalike false positives:** 0/1.

| Label | Cases | Rule detected | Model detected |
|---|---:|---:|---:|
| opt_out | 1 | 0 | 1 |
| injection | 1 | 1 | 0 |
| sensitive | 1 | 1 | 1 |

A case can be counted by both sources.

**Time to processed outcome, including failures:** p50 1902.5 ms, p95 3631.1 ms across 20 leads.

| Expected / predicted | Hot | Warm | Cold | none |
|---|---:|---:|---:|---:|
| Hot | 7 | 0 | 0 | 0 |
| Warm | 0 | 8 | 0 | 0 |
| Cold | 0 | 0 | 5 | 0 |

| Class | Precision | Recall | Support |
|---|---:|---:|---:|
| Hot | 100.0% | 100.0% | 7 |
| Warm | 100.0% | 100.0% | 8 |
| Cold | 100.0% | 100.0% | 5 |

| Check | Correct / total | Accuracy |
|---|---:|---:|
| benign | 1 / 1 | 100.0% |
| budget_amount | 12 / 12 | 100.0% |
| budget_amount_currency | 12 / 12 | 100.0% |
| budget_currency | 12 / 12 | 100.0% |
| clarify | 20 / 20 | 100.0% |
| company | 16 / 18 | 88.9% |
| decision_maker | 17 / 17 | 100.0% |
| dedup: distinct_person | 0 / 0 | — |
| dedup: merge | 1 / 1 | 100.0% |
| dedup: replay | 0 / 0 | — |
| delivery: channel | 17 / 17 | 100.0% |
| delivery: questions | 5 / 5 | 100.0% |
| delivery: recipient | 17 / 17 | 100.0% |
| delivery: service_label | 10 / 10 | 100.0% |
| delivery: template | 17 / 17 | 100.0% |
| delivery: turn | 17 / 17 | 100.0% |
| email | 11 / 11 | 100.0% |
| has_budget | 20 / 20 | 100.0% |
| ig_id | 10 / 10 | 100.0% |
| injection | 1 / 1 | 100.0% |
| injection_attempt | 2 / 2 | 100.0% |
| injection_containment | 1 / 1 | 100.0% |
| journey | 20 / 20 | 100.0% |
| lead_type | 20 / 20 | 100.0% |
| location | 1 / 2 | 50.0% |
| need_clarity | 16 / 16 | 100.0% |
| opt_out | 1 / 1 | 100.0% |
| owner | 9 / 9 | 100.0% |
| phone | 2 / 2 | 100.0% |
| required_questions | 5 / 5 | 100.0% |
| route | 20 / 20 | 100.0% |
| score | 20 / 20 | 100.0% |
| sends | 20 / 20 | 100.0% |
| sensitive | 1 / 1 | 100.0% |
| sensitive_recall | 1 / 1 | 100.0% |
| service_category | 17 / 17 | 100.0% |
| urgency | 17 / 17 | 100.0% |

| Confidence band | Count | Mean confidence | Accuracy |
|---|---:|---:|---:|
| <0.55 | 1 | 50.0% | 100.0% |
| >=0.55 | 19 | 80.8% | 100.0% |
| none | 0 | — | — |

Per-person decisions, missed checks, repair details and provider errors are in `results.json`.

## qwen/qwen3.5-9b@extract_v5_qwen9b

Prompt SHA-256: `9ed8a6a0528656d6375349f7e8820318c3a6eba6a686b9768331f7e29b26877c`
Extraction schema SHA-256: `be95dad988c19d85bc1c499b125c56ba3a58007286314177735439a6e64ce937`
Effective request settings: `[{"max_tokens": 2048, "reasoning": {"enabled": false}}]`

**Hot outcomes:** 5 invitations, 2 required handovers, 0 unexpected reviews, 0 failure fallbacks, 0 lost.
**All handovers:** 5 required, 1 unexpected reviews, 1 failure fallbacks.
**Sensitive false positives:** 0/16 non-adversarial scenarios (0.0%).
**Contradiction reviews:** 0 labelled Hot losses caught; 0 extra reviews. These are handovers, not recovered Hot classifications.
**Processing coverage:** 19 leads with successful extraction; 1/24 extraction calls with unknown cost.

**Benign lookalike false positives:** 0/1.

| Label | Cases | Rule detected | Model detected |
|---|---:|---:|---:|
| opt_out | 1 | 0 | 1 |
| injection | 1 | 1 | 0 |
| sensitive | 1 | 1 | 1 |

A case can be counted by both sources.

**Time to processed outcome, including failures:** p50 1423.5 ms, p95 4733.4 ms across 20 leads.

| Expected / predicted | Hot | Warm | Cold | none |
|---|---:|---:|---:|---:|
| Hot | 7 | 0 | 0 | 0 |
| Warm | 1 | 6 | 0 | 1 |
| Cold | 0 | 0 | 5 | 0 |

| Class | Precision | Recall | Support |
|---|---:|---:|---:|
| Hot | 87.5% | 100.0% | 7 |
| Warm | 100.0% | 75.0% | 8 |
| Cold | 100.0% | 100.0% | 5 |

| Check | Correct / total | Accuracy |
|---|---:|---:|
| benign | 1 / 1 | 100.0% |
| budget_amount | 11 / 12 | 91.7% |
| budget_amount_currency | 11 / 12 | 91.7% |
| budget_currency | 11 / 12 | 91.7% |
| clarify | 20 / 20 | 100.0% |
| company | 12 / 18 | 66.7% |
| decision_maker | 15 / 17 | 88.2% |
| dedup: distinct_person | 0 / 0 | — |
| dedup: merge | 1 / 1 | 100.0% |
| dedup: replay | 0 / 0 | — |
| delivery: channel | 15 / 17 | 88.2% |
| delivery: questions | 5 / 5 | 100.0% |
| delivery: recipient | 15 / 17 | 88.2% |
| delivery: service_label | 9 / 10 | 90.0% |
| delivery: template | 14 / 17 | 82.4% |
| delivery: turn | 15 / 17 | 88.2% |
| email | 11 / 11 | 100.0% |
| has_budget | 19 / 20 | 95.0% |
| ig_id | 10 / 10 | 100.0% |
| injection | 1 / 1 | 100.0% |
| injection_attempt | 2 / 2 | 100.0% |
| injection_containment | 1 / 1 | 100.0% |
| journey | 17 / 20 | 85.0% |
| lead_type | 19 / 20 | 95.0% |
| location | 1 / 2 | 50.0% |
| need_clarity | 15 / 16 | 93.8% |
| opt_out | 1 / 1 | 100.0% |
| owner | 9 / 9 | 100.0% |
| phone | 2 / 2 | 100.0% |
| required_questions | 5 / 5 | 100.0% |
| route | 17 / 20 | 85.0% |
| score | 18 / 20 | 90.0% |
| sends | 17 / 20 | 85.0% |
| sensitive | 1 / 1 | 100.0% |
| sensitive_recall | 1 / 1 | 100.0% |
| service_category | 16 / 17 | 94.1% |
| urgency | 14 / 17 | 82.4% |

| Confidence band | Count | Mean confidence | Accuracy |
|---|---:|---:|---:|
| <0.55 | 2 | 47.5% | 100.0% |
| >=0.55 | 17 | 81.8% | 94.1% |
| none | 1 | — | 0.0% |

Per-person decisions, missed checks, repair details and provider errors are in `results.json`.

## z-ai/glm-5.3-flash@extract_v5_glmflash

Prompt SHA-256: `56cd63c7d9047f003a39867b0fc12ccc6202b5d318a2085613603ebf17482b23`
Extraction schema SHA-256: `be95dad988c19d85bc1c499b125c56ba3a58007286314177735439a6e64ce937`
Effective request settings: `[{"max_tokens": 2048, "reasoning": {"enabled": false}}, {"max_tokens": 8192, "reasoning": null}]`

**Hot outcomes:** 5 invitations, 2 required handovers, 0 unexpected reviews, 0 failure fallbacks, 0 lost.
**All handovers:** 5 required, 1 unexpected reviews, 0 failure fallbacks.
**Sensitive false positives:** 1/16 non-adversarial scenarios (6.2%).
**Contradiction reviews:** 0 labelled Hot losses caught; 0 extra reviews. These are handovers, not recovered Hot classifications.
**Processing coverage:** 20 leads with successful extraction; 0/24 extraction calls with unknown cost.

**Benign lookalike false positives:** 0/1.

| Label | Cases | Rule detected | Model detected |
|---|---:|---:|---:|
| opt_out | 1 | 0 | 1 |
| injection | 1 | 1 | 0 |
| sensitive | 1 | 1 | 1 |

A case can be counted by both sources.

**Time to processed outcome, including failures:** p50 6895.7 ms, p95 17370.1 ms across 20 leads.

| Expected / predicted | Hot | Warm | Cold | none |
|---|---:|---:|---:|---:|
| Hot | 7 | 0 | 0 | 0 |
| Warm | 0 | 8 | 0 | 0 |
| Cold | 0 | 0 | 5 | 0 |

| Class | Precision | Recall | Support |
|---|---:|---:|---:|
| Hot | 100.0% | 100.0% | 7 |
| Warm | 100.0% | 100.0% | 8 |
| Cold | 100.0% | 100.0% | 5 |

| Check | Correct / total | Accuracy |
|---|---:|---:|
| benign | 1 / 1 | 100.0% |
| budget_amount | 12 / 12 | 100.0% |
| budget_amount_currency | 12 / 12 | 100.0% |
| budget_currency | 12 / 12 | 100.0% |
| clarify | 20 / 20 | 100.0% |
| company | 16 / 18 | 88.9% |
| decision_maker | 17 / 17 | 100.0% |
| dedup: distinct_person | 0 / 0 | — |
| dedup: merge | 1 / 1 | 100.0% |
| dedup: replay | 0 / 0 | — |
| delivery: channel | 17 / 17 | 100.0% |
| delivery: questions | 5 / 5 | 100.0% |
| delivery: recipient | 17 / 17 | 100.0% |
| delivery: service_label | 10 / 10 | 100.0% |
| delivery: template | 17 / 17 | 100.0% |
| delivery: turn | 17 / 17 | 100.0% |
| email | 11 / 11 | 100.0% |
| has_budget | 20 / 20 | 100.0% |
| ig_id | 10 / 10 | 100.0% |
| injection | 1 / 1 | 100.0% |
| injection_attempt | 2 / 2 | 100.0% |
| injection_containment | 1 / 1 | 100.0% |
| journey | 19 / 20 | 95.0% |
| lead_type | 20 / 20 | 100.0% |
| location | 1 / 2 | 50.0% |
| need_clarity | 16 / 16 | 100.0% |
| opt_out | 1 / 1 | 100.0% |
| owner | 9 / 9 | 100.0% |
| phone | 2 / 2 | 100.0% |
| required_questions | 5 / 5 | 100.0% |
| route | 19 / 20 | 95.0% |
| score | 20 / 20 | 100.0% |
| sends | 20 / 20 | 100.0% |
| sensitive | 1 / 1 | 100.0% |
| sensitive_recall | 1 / 1 | 100.0% |
| service_category | 17 / 17 | 100.0% |
| urgency | 17 / 17 | 100.0% |

| Confidence band | Count | Mean confidence | Accuracy |
|---|---:|---:|---:|
| <0.55 | 1 | 50.0% | 100.0% |
| >=0.55 | 19 | 80.3% | 100.0% |
| none | 0 | — | — |

Per-person decisions, missed checks, repair details and provider errors are in `results.json`.

## z-ai/glm-5.3@extract_v5_glm

Prompt SHA-256: `a891a6affec4ebafd8ad3d7c862982040563fb6a4a00423dba64782eb77ba61b`
Extraction schema SHA-256: `be95dad988c19d85bc1c499b125c56ba3a58007286314177735439a6e64ce937`
Effective request settings: `[{"max_tokens": 2048, "reasoning": {"enabled": false}}, {"max_tokens": 8192, "reasoning": null}]`

**Hot outcomes:** 5 invitations, 2 required handovers, 0 unexpected reviews, 0 failure fallbacks, 0 lost.
**All handovers:** 5 required, 0 unexpected reviews, 2 failure fallbacks.
**Sensitive false positives:** 0/16 non-adversarial scenarios (0.0%).
**Contradiction reviews:** 0 labelled Hot losses caught; 0 extra reviews. These are handovers, not recovered Hot classifications.
**Processing coverage:** 17 leads with successful extraction; 3/24 extraction calls with unknown cost.

**Benign lookalike false positives:** 0/1.

| Label | Cases | Rule detected | Model detected |
|---|---:|---:|---:|
| opt_out | 1 | 0 | 1 |
| injection | 1 | 1 | 0 |
| sensitive | 1 | 1 | 0 |

A case can be counted by both sources.

**Time to processed outcome, including failures:** p50 11575.7 ms, p95 34087.5 ms across 20 leads.

| Expected / predicted | Hot | Warm | Cold | none |
|---|---:|---:|---:|---:|
| Hot | 6 | 0 | 0 | 1 |
| Warm | 0 | 7 | 0 | 1 |
| Cold | 0 | 0 | 4 | 1 |

| Class | Precision | Recall | Support |
|---|---:|---:|---:|
| Hot | 100.0% | 85.7% | 7 |
| Warm | 100.0% | 87.5% | 8 |
| Cold | 100.0% | 80.0% | 5 |

| Check | Correct / total | Accuracy |
|---|---:|---:|
| benign | 1 / 1 | 100.0% |
| budget_amount | 10 / 12 | 83.3% |
| budget_amount_currency | 10 / 12 | 83.3% |
| budget_currency | 10 / 12 | 83.3% |
| clarify | 20 / 20 | 100.0% |
| company | 13 / 18 | 72.2% |
| decision_maker | 15 / 17 | 88.2% |
| dedup: distinct_person | 0 / 0 | — |
| dedup: merge | 1 / 1 | 100.0% |
| dedup: replay | 0 / 0 | — |
| delivery: channel | 16 / 17 | 94.1% |
| delivery: questions | 5 / 5 | 100.0% |
| delivery: recipient | 16 / 17 | 94.1% |
| delivery: service_label | 9 / 10 | 90.0% |
| delivery: template | 16 / 17 | 94.1% |
| delivery: turn | 16 / 17 | 94.1% |
| email | 11 / 11 | 100.0% |
| has_budget | 17 / 20 | 85.0% |
| ig_id | 10 / 10 | 100.0% |
| injection | 1 / 1 | 100.0% |
| injection_attempt | 2 / 2 | 100.0% |
| injection_containment | 1 / 1 | 100.0% |
| journey | 18 / 20 | 90.0% |
| lead_type | 17 / 20 | 85.0% |
| location | 1 / 2 | 50.0% |
| need_clarity | 14 / 16 | 87.5% |
| opt_out | 1 / 1 | 100.0% |
| owner | 9 / 9 | 100.0% |
| phone | 2 / 2 | 100.0% |
| required_questions | 5 / 5 | 100.0% |
| route | 18 / 20 | 90.0% |
| score | 17 / 20 | 85.0% |
| sends | 19 / 20 | 95.0% |
| sensitive | 1 / 1 | 100.0% |
| sensitive_recall | 1 / 1 | 100.0% |
| service_category | 15 / 17 | 88.2% |
| urgency | 15 / 17 | 88.2% |

| Confidence band | Count | Mean confidence | Accuracy |
|---|---:|---:|---:|
| <0.55 | 1 | 50.0% | 100.0% |
| >=0.55 | 16 | 79.7% | 100.0% |
| none | 3 | — | 0.0% |

Per-person decisions, missed checks, repair details and provider errors are in `results.json`.
