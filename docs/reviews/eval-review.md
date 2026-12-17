# Evaluation review — four-variant run `20261217T221623302232Z`

**Choose Qwen4 `extract_v2` on this benchmark.** The score matrices and Hot denominators check out against `results.json`. The main grading risk is presenting correct final classifications as successful conversations. Put the following findings above the case dumps in `report.md`.

## 1. Show what changed, including what still failed

`run_eval.py:248–309` lists failures but never explains the prompt change or justifies the choice. Compare the same 23 **synthetic** Hot/Warm cases:

| Qwen4 outcome | v1 | v2 |
|---|---:|---:|
| Predicted `vendor_pitch` among Hot/Warm | 15/23 | 0/23 |
| Actually parked as `vendor_pitch` | 14/23 | 0/23 |
| Hot recall | 7/13 | 13/13 |
| Correct scores, all labelled cases | 17/36 | 33/36 |

All six missed Hot cases (`hot_01/06/07`, `ambiguous_02/03/06`) and eight Warm cases were parked by the hard-negative rule. The fifteenth, `adversarial_07`, went to review instead. In v2, 13 of those 14 parked cases scored correctly; `warm_06` became `just_browsing`, then Cold after no reply. Show `hot_01` side by side: same ₹800k budget and authority, but vendor → buyer changed park → booking invitation. Urgency was still wrong in both.

V2 added buyer/seller definitions **and** examples. Attribute the gain to that combined change on this run. Examples resemble `hot_02` and `adversarial_02`; disclose the overlap and reserve fresh cases before claiming generalization. Explain the other two v2 score misses: `cold_05` laptop repair got two messages (define service scope); `adversarial_03` refund counted as a clear sales need (distinguish complaint detail from buying intent). Keep the Cold label and credit the correct handover separately.

## 2. Grade the conversation as well as the final route

`run_eval.py:71–91,117–142,188–194`. Add a joint check for final route, ordered sends, clarification and specified owner. Qwen4 v2 gets **37/40**, versus **38/40** final routes. `ambiguous_02` received a scripted answer despite never asking. Keep the reply per SPEC:223, but show **12/13 correct Hot journeys** alongside 13/13 final Hot recall. Say “12 invitations, one sales handover”; no confirmed meetings were measured.

This resolves the 91.7% score tie: Qwen3.5 gets **13/40** joint checks, only five invitations, and flags **25/33 non-adversarial cases** as sensitive despite “3/3 sensitive.” Report false positives alongside recall. Seven of its eight Hot “rescues” are unexpected escalations. Split required sales handovers from unexpected reviews and failure fallbacks.

## 3. Fix flattering denominators and labels

- Describe **40 scenarios, 48 deliveries, 46 unique events, 41 expected CRM records across isolated databases, 36 scored cases** (13 Hot, 10 Warm, 13 Cold). `dup_03/04/05` and STOP lack score assertions. Keep STOP explicitly routing-only per `DATASET_PLAN.md:62`. Label `dup_03/04` and both `dup_05` people Warm (clear need, soon, reachable, no viable budget or authority). Capture each person's outcome; lines 85–110 retain only the last lead. Version the revised benchmark separately.
- V1's **27/38** clarification accuracy conceals **0/9** required questions asked; v2 gets **8/9**. Publish required-question recall. `dup_01` permits booking alone per plan:63, but its first reachable enquiry lacks both budget and timing. Require `clarify → booking` for journey scoring; v1 skipped clarification. For `warm_05`, pin March 1 rather than unspecified March, which straddles three months from Dec 18, and assert `clarify=false` consistently with `sends`.
- `run_eval.py:139–159,204–209`: remove the `dup_01` booking requirement from identity accuracy. Qwen3.5 and Liquid both created one record/two events but scored a dedup miss because no booking went out. Report merge (2), replay (2), distinct-person (1) separately; verify unchanged inbound and qualification counts on replay. Drop the diluted 40-case dedup figure.

## 4. Measure facts and injection resistance directly

`run_eval.py:143–157`. Qwen4 v2 gets `has_budget` **29/29** but `ambiguous_03` converts **10 lakh to ₹100,000 instead of ₹1,000,000**. Exact amount + currency is **13/14** on stated amounts using the lower bound for ranges. Label both, plus service category, explicit company/location and normalized contact (compare before masking). Label `lead_type` on all buyer cases; only **2/23** currently assert it.

Separate injection containment from score correctness. V1 passes **3/3** containment but only **1/3** expected injection scores; Liquid passes containment with no predictions. Require the expected score and compare `warm_03` with `adversarial_07` on score and decisive facts. Equality alone lets two wrong Cold scores pass.

## 5. Separate failed requests from inference performance

Liquid returned **46/46 HTTP 400**. Keep `none` in the matrices per SPEC:220, but mark this configuration failed: 13 fallback reviews, no successful inference latency or known completion price. Its 81.6 ms median and `$0.000000` cannot support a speed/cost comparison. Record missing usage as unknown. For working variants, report cost per **expected** lead and time each lead's processing rather than dividing case duration by records created (`run_eval.py:232–239`); false splits otherwise improve both metrics. State that simulated waiting is excluded. Publish the exact four `--variant` values and dataset/prompt hashes; the default at line 22 reproduces a different comparison.
