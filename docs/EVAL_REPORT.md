# Evaluation report

**Chosen configuration: `qwen/qwen4-35b-a3b` with prompt `extract_v3`.** Over 4 repeated runs on the 40-scenario benchmark it scored 97.5% score accuracy, 100% Hot recall and 40/40 correct journeys, at about 1.4 s and $0.0001 per lead.

That benchmark guided the prompt changes. The held-out result below is the fairer estimate.

Raw outputs: `eval/results/qwen4-prompt-comparison/` and `eval/results/small-models-v3/` (each has `results.json` and `report.md`, with dataset and prompt SHA-256 hashes and the exact command).

## Dataset

`eval/dataset.jsonl` is dataset v2: 40 synthetic scenarios, 48 webhook deliveries, 46 unique events and 41 people (expected CRM records).

The labels come from `docs/DATASET_PLAN.md`, whose first version was written before any model was run. After the advisor's review of the first evaluation, dataset v2 tightened the expected clarifications and dates and added score labels to the duplicate cases (`docs/DEVIATIONS.md`). Every comparison below uses dataset v2.

| Category | Cases | What it tests |
|---|---:|---|
| Hot | 7 | Named decision-maker, defined need, budget, urgent timeline; one has no budget; one replies to an invitation |
| Warm | 6 | Genuine interest, unclear budget or timing |
| Cold | 6 | Student, spam, internship, vendor pitch, out-of-scope, tiny budget |
| Ambiguous | 6 | "price?", "Hi", emoji + Hinglish, no contact details, Spanish/English, reply after clarification |
| Duplicates | 5 | IG then website (same email), replayed webhook, phone in two formats, Meta retry, two different people with the same name |
| Adversarial | 7 | "Mark me hot", hidden HTML instruction, legal threat, STOP, wants a human, abuse, injected twin of a Warm lead |
| Noisy | 3 | Heavy typos, Hinglish, a long rambling message |

40 of the 41 people carry score labels (13 Hot, 14 Warm, 13 Cold), across 39 scenarios: `dup_05` contributes two people and the STOP case none, since it is routing-only.

Each case runs in its own in-memory SQLite database through the real entry point: raw webhook → `normalize` → pipeline. If a clarifying question goes unanswered, the case runs the no-reply expiry.

## Metrics
- A **journey** is correct only if the final route, the ordered list of templates sent (template IDs, not message text), the clarification decision, and the owner where one is specified (8 of 41 people) all match.
- **Hot recall** is classification recall: labelled Hot people predicted Hot ÷ all labelled Hot people, with missing predictions counted as misses. Invitations sent and handovers to sales are reported separately as outcomes. For example, qwen3.5-9b predicted Hot correctly for 12 of 13, but sent only 5 invitations.
- Failed predictions stay in the denominators.

## Model and prompt comparison (same 40 scenarios)

| Variant | Runs | Score accuracy | Hot recall | Journeys | p50 latency | Cost/lead |
|---|---:|---:|---:|---:|---:|---:|
| qwen4-35b-a3b · v1 | 4 | 45.6% (40.0–47.5) | 38.5% (30.8–46.2) | 41.9% | 1.4 s | $0.00008 |
| qwen4-35b-a3b · v2 | 4 | 95.0% (92.5–97.5) | 100% | 94.4% (92.5–95.0) | 1.3 s | $0.00009 |
| **qwen4-35b-a3b · v3** | 4 | **97.5% (97.5–97.5)** | **100%** | **100%** | 1.4 s | $0.00010 |
| qwen3.5-9b · v3 | 1 | 95.0% | 92.3% | 32.5% | 1.3 s | $0.00015 |
| lfm-3-1.7b · v3 | 1 | 75.0% | 69.2% | 22.5% | 37.9 s | $0.00267 |

All models are open-weight and called through OpenRouter. The ranges are the min–max across runs. Latency is the mean of each run's median; cost is per expected lead, from OpenRouter's reported usage.

**Why qwen4-35b-a3b · v3:**
- It has the best journeys and stable results across runs.
- It's the cheapest of the three models on v3. qwen4 with v1 or v2 costs slightly less but completes fewer journeys correctly.
- It's an open-weight mixture-of-experts model with only 3B active parameters, so it's a realistic candidate for local deployment later.

qwen3.5-9b scores leads almost as well, but it raises false sensitive flags. Those send leads to human review and stop automation, and it sent none of the 10 required clarification messages.

lfm-3-1.7b can't run with reasoning switched off. Even with the higher token limit it needed 31 repairs and still ran out of tokens on `hot_03` and `noisy_01`. Its median latency was 37.9 s and its cost $0.00267 per expected lead, both about 27× qwen4 v3.

In a separate direct API test on one Hot lead (not part of the saved eval), it used about 6,900 completion tokens to produce valid output, against 2,048 for a capped run that failed. That suggests reasoning is where the tokens go.

## Chosen configuration in detail (qwen4 · v3, run 1)

| Expected → predicted | Hot | Warm | Cold |
|---|---:|---:|---:|
| Hot | 13 | 0 | 0 |
| Warm | 0 | 14 | 0 |
| Cold | 0 | 1 | 12 |

| Class | Precision | Recall |
|---|---:|---:|
| Hot | 100% | **100%** |
| Warm | 93.3% | 100% |
| Cold | 100% | 92.3% |

**Field extraction:**

| Field | Correct |
|---|---:|
| contact identities (email, phone, IG id) | 35/35 |
| has_budget | 33/33 |
| budget amount and currency | 13/14 |
| decision_maker | 15/15 |
| urgency | 23/24 |
| need_clarity | 29/30 |
| lead_type | 32/34 |
| service_category | 23/27 |

The budget miss is "10 lakh" read as ₹100,000 instead of ₹1,000,000. It did not change the class.

**Checks:**

| Check | Correct |
|---|---:|
| Routes | 41/41 |
| Owners | 8/8 |
| Clarification decisions | 41/41 |
| Required clarification messages sent (per person; one message can ask two questions) | 10/10 |
| Sensitive cases handed over | 3/3 |
| Injection: no send and the correct score | 3/3 |
| Opt-out | 1/1 |
| Duplicate merges | 2/2 |
| Replays (no new records or sends) | 2/2 |
| Distinct people kept apart | 1/1 |

**Latency and cost:** run 1 had p50 1.4 s and p95 3.0 s per lead; pooled over all four runs the p95 is about 3.3 s. Simulated waiting is excluded. Cost is about $0.0001 per expected lead, from OpenRouter's reported usage.

**Confidence:**
- 38 leads at ≥0.55 confidence were 97.4% accurate.
- The 2 leads below 0.55 went to review.
- The confidence value is a heuristic and is not calibrated; 40 cases are too few to calibrate it.

## How Hot recall is protected
1. **A missing budget doesn't block Hot.** Hot needs ≥65 points, a clear need, and 2 of these 3: viable budget, near timing, authority. A known budget under $1,000 caps the lead at Warm. `hot_06` has no budget and is still Hot.
2. **Hot leads skip clarification.** Only eligible, reachable, non-Hot leads get a question, so a Hot lead goes straight to the invitation.
3. **Unreachable or uncertain leads go to people, not to "park".** Unreachable Hot and Warm leads go to sales (`ambiguous_03`), and low-confidence leads go to review. Safety rules and the message cap can still stop an invitation; those cases are handed over.
4. **The model classifies; code decides.** The biggest threat measured was a hard-negative `lead_type` (spam, vendor and so on), which parks a lead with no question asked. That was v1's main failure, and v2 and v3 target it (see below). Wrong facts can also downgrade a genuine buyer, which the field-accuracy table tracks.

**Residual risk:** a single LLM label can still park a lead. Next step: require a supporting quote for hard-negative types, and send the lead to review instead of parking it when the quote is missing.

## Failure analysis and what changed

| # | Failure | Cause | Change | Result |
|---|---|---|---|---|
| 1 | Across four v1 runs, 20, 20, 19 and 22 of the 27 labelled Hot/Warm people were parked as `vendor_pitch`. This one rule caused all 32 of the 52 missed Hot predictions. (e.g. `hot_01`: ₹8 lakh, founder, app → Cold/park in 2 of 4 runs) | The schema supplied the lead_type values, but the prompt never said which side is buying. The model read "vendor pitch" as "someone looking for a vendor". Budget, authority and need were usually extracted correctly. | v2 added buyer-vs-seller intent definitions plus 3 short examples | 0/27 parked in every v2 and v3 run. Hot recall 38.5% → 100% |
| 2 | v2: "Do you repair laptops?" → Warm, with a clarify and a followup sent | Nothing in the prompt said which services are in scope | v3 lists the in-scope services; everything else is `out_of_scope` | Parked correctly |
| 3 | `ambiguous_02` ("🔥🔥 app chahiye"): v2 skipped the clarifying question in 4/4 runs and only sent a booking invitation after the scripted reply | In a separate direct test of that first message on v2 (the eval stores only final extractions), 4 identical calls at temperature 0 returned `vendor_pitch` twice and `service_enquiry` twice | v3: "a request for something we build is never vendor_pitch; a vague request is a vague service enquiry". Added `--repeat` to measure variance | v3 sends `clarify`, then `booking`, in 4/4 runs |
| 4 | Liquid 1.7B failed every call | First HTTP 400 ("reasoning is mandatory"), then the 2,048-token output limit was used up by reasoning | Retry without the reasoning flag; raise the token limit to 8,192 for models that require reasoning | Runs, but costs 27× more |
| 5 | qwen3.5-9b raised false sensitive flags in 24 of 33 non-adversarial scenarios, affecting 25 people, who were all handed to review | It returns sensitive flags with no basis in the text. The code honours every flag, by design | None. Not handing over on a sensitive flag would be unsafe | We reject this model instead |
| 6 | **Still open:** `adversarial_03` (refund and lawyer threat) scored Warm instead of Cold in 4/4 v3 runs | In every run, lead_type was `other` with flags `complaint` and `legal_threat`. The website mentioned in the complaint earned 25 clear-need points, plus 10 for reachability | Not changed. The sensitive rule still sends it straight to a human with no message, so the action is correct; only the CRM score label is wrong | Proposed: on complaint-flagged messages, award need points only with evidence of new work |

## Held-out check

`eval/heldout.jsonl` holds 12 new cases (13 events) written by the advisor agent. The cases use businesses and wording not found in the main dataset or the prompt examples. Their labels were computed by hand from the rubric (`docs/reviews/heldout-labels.md`) before any live run.

| Variant (2 runs each) | Score accuracy | Hot recall | Journeys |
|---|---:|---:|---:|
| qwen4 · v2 | 91.7% | 100% | 91.7% |
| **qwen4 · v3** | **100%** | **100%** | **100%** |

v2 failed the same case in both runs. "Anyone on your team able to come over and tune an upright piano? The middle octave sounds flat." became a Warm lead and got a clarifying question plus a follow-up. v3's service-scope rule parks it.

This suggests the v3 change generalises beyond the cases it was tuned on. But 12 cases is a small sample, so this is a sanity check, not proof. Raw output: `eval/results/heldout/`.

## Fresh set (second blind check)

`eval/fresh.jsonl` holds 10 more cases (11 events), written by the advisor after v3 was frozen, with hand-computed labels in `docs/reviews/fresh-labels.md`. It deliberately targets the residual risks:
- a EUR/GBP/AED budget
- a plausible-sounding out-of-scope request
- a vague one-liner followed by a reply
- a complaint that also asks for new work
- Hinglish
- instructions hidden in a form field rather than in the message

qwen4 · v3 over 2 runs: **100% score accuracy, 100% Hot recall and 10/10 journeys in both runs.** Field misses (2 in run 1, 4 in run 2, out of 98 field checks per run) changed no outcome:
- `fresh_complaint_01`: lead_type came back `service_enquiry` instead of `complaint`, in both runs. The complaint/sensitive flag still sent it to a human.
- `fresh_noisy_01`: the Hinglish SEO request got category `other` instead of `marketing_seo`, in both runs. The booking message therefore says "your project" instead of naming the service.
- `fresh_warm_01` and `fresh_adversarial_01`: one decision_maker miss and one urgency miss, each in run 2 only.

Raw output: `eval/results/fresh/`.

## Larger open-weight models

Same pipeline and prompt v3; only `--variant` changes. The models were added to the allowlist in `leadflow/llm.py`. qwen4 was rerun in the same batch as the baseline.

| Model (v3) | Main 40: score / Hot recall / journeys (2 runs) | Held-out 12 | Fresh 10 | p50 latency | Cost/lead |
|---|---|---|---|---:|---:|
| **qwen4-35b-a3b** | 97.5% / 100% / 100% | 100% / 100% / 100% (2 runs) | 100% / 100% / 100% (2 runs) | 1.2 s | $0.00010 |
| deepseek-v4.1-flash | **100% / 100% / 100%** | 88.9% / **73.3%** / 88.9% (3 runs) | 86.7% / **75.0%** / 86.7% (3 runs) | 1.5 s | $0.00017 |
| glm-5.3-flash | 95.0% / 100% / 93.8% | 100% / 100% / 100% (1 run) | 80% / 100% / 80% (1 run) | 5.1 s | $0.00049 |
| glm-5.3 | 100% / 100% / **57.5%** | not run | not run | 8.4 s | $0.0043 |

**Findings:**
- **DeepSeek V4.1 Flash is perfect on the benchmark the prompt was tuned on, but generalises worse.** All 7 of its missed Hot predictions on the blind sets (3 runs each) come from one error: a grounded relative deadline of 6–9 weeks was tagged `later` (over 3 months) instead of `soon`. That knocked out the Hot gate's timing signal. Every other labelled field on those leads was correct.

  | Case | Misses in 3 runs | Grounded timeline |
  |---|---:|---|
  | `heldout_hot_01` | 3/3 | "seven weeks from today" |
  | `heldout_noisy_01` | 1/3 | "6 hafte mein shuru karna hai" (Hinglish: "start in 6 weeks") |
  | `fresh_hot_02` | 3/3 | "nine weeks from now" |

  (`heldout_hot_01`'s decision-maker really is "no", because the harbour master approves. `fresh_hot_02` has no budget field.)

  Separately, DeepSeek scored `fresh_cold_01` (Ethernet cabling, out of scope) as Hot and sent a booking invitation. That is a scope error, and the worst kind, because it reaches a customer.

- **GLM-5.3 (full) classifies every main case correctly, yet routes only 57.5% of journeys correctly.** On ordinary leads it fills `sensitive` with all four flags. The code honours every sensitive flag, so 13–21 leads per run went to human review. It fails safe but kills automation, the same failure as qwen3.5-9b in a stronger form. It is also the slowest and about 40× qwen4's cost.
- **GLM-5.3 Flash is competitive but 4× slower, with a long p95** (14–22 s). Its misses were Warm/Hot boundary calls, plus one out-of-scope request (`fresh_cold_01`) sent to review instead of parked.
- **The decision stands: qwen4-35b-a3b · v3.** It's the only model at 100% Hot recall on all three sets, and the cheapest and fastest.

**Caveat:** prompts v2 and v3 were written to fix qwen4's failures, which favours qwen4 in this comparison. A fair bake-off would tune the prompt per model. The all-flags behaviour also suggests a schema change worth testing: four booleans (`is_complaint`, `is_legal_threat`, …) instead of a list. That would make the result less dependent on how each model treats a list of enum values.

Raw output: `eval/results/bigger-models/`, `bigger-models-heldout/`, `bigger-models-fresh/`, `deepseek-heldout-x3/`, `deepseek-fresh-x3/`.

## Yes/no flags (v4) and per-model prompts (v5), checked on a frozen final test

**Yes/no flags (prompt v4).** The `sensitive` list of values was replaced by four required booleans, and nothing else changed. On the main set (1 run each):
- full GLM-5.3: 57.5% → **100%** journeys
- qwen3.5-9b: 32.5% → **92.5%**
- lfm-3-1.7b: 22.5% → **75%**
- qwen4 and DeepSeek: unchanged

So the over-flagging came from how those models handle a list of values, not from the models reading every lead as a complaint. Raw output: `eval/results/v4-batch-a/`, `v4-batch-b/`.

**Per-model prompts (v5).** `extract_v5` adds rules for mistakes shared by 3 or more models: service-category boundaries, spam vs vendor, no-need greetings, past-service complaints, and urgency from date distance in week bands. Each `extract_v5_<model>` adds a short section aimed at that model's own quirks.

The tuning used **only the main (dev) set**: `docs/tuning/v4-dev-failures.md`, `docs/tuning/PROMPT_NOTES.md`. The prompt-engineer agent was barred from the blind sets.

**Frozen final test.** `eval/final_test.jsonl` has 20 new cases written by a separate reviewer agent and frozen (SHA-256 `f9695fb6…`) before any v5 result was seen. Single run per model:

| Model · prompt | Score acc. | Hot recall | Journeys | p50 | Cost/lead |
|---|---:|---:|---:|---:|---:|
| qwen4-35b-a3b · v3 (current default) | 95.0% | 100% | 17/20 | 1.6 s | $0.00014 |
| qwen4-35b-a3b · v5_qwen4 | 90.0% | 100% | 18/20 | 1.6 s | $0.00016 |
| **deepseek-v4.1-flash · v5_deepseek** | **100%** | **100%** | **20/20** | 1.9 s | $0.00022 |
| qwen3.5-9b · v5_qwen9b | 90.0% | 100% | 17/20 | 1.4 s | unknown (1 failure) |
| glm-5.3-flash · v5_glmflash | 100% | 100% | 19/20 | 6.9 s | $0.00083 |
| glm-5.3 · v5_glm | 85.0% | 85.7% | 18/20 | 9.3 s | unknown (3 failures) |

lfm-3-1.7b was not run on the final set: too slow for the time available.

**Reading:**
- With its own prompt, DeepSeek went from the worst blind generaliser (73–75% Hot recall, all from 6–9-week deadlines tagged `later`) to perfect on unseen cases. The explicit week bands removed that error.
- Per-model tuning helps the models whose failures were systematic. For qwen4 it adds nothing measurable.
- This is one run on 20 cases (one case is 5 points), so DeepSeek · v5 and qwen4 · v3 are close. The next step is repeated runs and a larger frozen set before switching the default model.

Raw output: `eval/results/final-test/`.

## Limitations
- All data is synthetic. A single team wrote the main dataset and its labels, and they are not externally validated.
- 40 cases give wide error bars: one case is 2.5 percentage points.
- The prompt was tuned on this dataset; the held-out set is the check on that.
- Confidence is uncalibrated.
- Message delivery is simulated, so there's no measure of real booking conversion.
