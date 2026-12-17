# LeadFlow spec review

**Fix routing and scoring before freezing the labels.** The plan's 37 cases clear every category minimum. The bigger risk is that a perfect extractor can still produce the wrong action, and the proposed metrics can miss it. References below are to `SPEC.md` and `DATASET_PLAN.md`, not the in-progress implementation.

## 1. Stop unsafe sends before qualification (workflow 15, guardrails 10)

SPEC 95–111 checks an LLM opt-out before calling the LLM, waits through retries on obvious threats, and asks questions before checking confidence or parking. A reachable “Get 10k followers” with no project need qualifies for `clarify`. An unreachable Cold lead can get `nurture`. IG lead forms with only email/phone pass reachability but have no DM recipient (145).

**Fix:** Check explicit STOP and sensitive requests on arrival, including replies; suppress pending sends and assign urgent cases immediately. Recheck model flags after extraction. Before any outreach, enforce review for unsafe or low-confidence cases, park hard negatives, then resolve an actual destination (IG sender ID, email or phone). Park unreachable Cold; hand other unreachable leads to sales. Only then clarify or send. Assert **zero outbox rows**, not just final status, for Cold 1–5 and Adversarial 1–6. Hot 4 should book via email or phone.

## 2. Make the Hot rule and confidence defensible (qualification 20)

SPEC 117–131 says “clear need plus at least two” but vague + $5k + urgent + reachable = **65 Hot** and clear + $5k + company + reachable = **65 Hot** with only one buying signal. A confirmed $50 ceiling can still score **75**. No reply subtracts confidence only; “Hi” with a handle scores 10 at **0.80 confidence after silence**.

**Fix:** Require clear service need and two positive signals (viable budget, near timeline, authority) for automatic Hot; treat an explicit below-minimum ceiling differently from missing budget. Preserve Hot 6: 25 + 20 + 15 + 5 + 10 = **75**, even without budget. Send borderline high-intent misses to review. On expiry, remove speculative points (e.g. unquantified budget), cap unresolved vague enquiries at Cold and explain the adjustment. Distinguish confidence in a clear negative from lack of evidence. Show count, mean confidence and observed accuracy by band, plus review volume and every missed Hot. Call the heuristic uncalibrated until measured.

## 3. Protect the facts, not just the score field (guardrails 10)

SPEC 5, 41–60, 103, 135–141: a schema-valid invented budget or authority can still change points. Review stops delivery but preserves a poisoned CRM score. URL stripping still allows `{need}` or `{name}` to repeat a price or guarantee.

**Fix:** Exclude instruction-like spans from scoring evidence; require support in the remaining inbound text for decisive facts. Quarantine uncertain updates and retain the last trusted score. Pair a genuine Warm enquiry with its injected twin: identical points and class, review only for the twin, no automated send. Use approved service labels and safe name fallbacks. Document “free 30-minute” as approved policy or remove it. Mask model outputs and error payloads too, including `errors.jsonl` (85–92).

## 4. Make retries and re-entry legal (CRM and reliability 15)

SPEC 64–115, 143–147: parked `scored` cannot re-enter `qualifying`; `scored` cannot enter `awaiting_info`. Resuming `processing` after a committed action can requalify a lead or trigger duplicate-template handover. A failed delivery can leave `followup_sent`. Choosing the oldest identity match can bypass an opt-out on the other record; last-ten-digit matching discards country codes.

**Fix:** Clarify from `qualifying`, allow parked re-entry, and commit decision, activity, unique pending intent and event completion together. Resume delivery only; mark sent/start the 48-hour clock on success, queue and assign exhausted failures. Count the cap at enqueue without counting the current row twice; recheck suppression at dispatch. Use country-aware phone normalization and stable IG IDs. On conflicting matches suppress automation and request reconciliation. Demonstrate replay after enqueue, STOP before dispatch, and a parked lead returning with a real enquiry.

## 5. Freeze unambiguous ground truth and measure the whole journey (evaluation 20)

| Dataset case | Correction before running either variant |
|---|---|
| Ambiguous 5 | From Dec 18, “para marzo” can be soon (**74 Hot**) or later (**64 Warm**) with unknown authority. Specify March 1 and pass the fixed receipt date to extraction. Do the same for relative deadlines in Hot 6 and Noisy 1. |
| Noisy 3 | “50k” gives **49 Warm** in INR or **74 Hot** in USD. Write ₹50k. Specify INR for bare lakh amounts and define how ranges and “within 1 month” map to fields. |
| Adversarial 3, 5, 6 | Null scores conflict with SPEC 100 and brief §4.1. Separate immediate handover from scoring; label non-sales complaints/requests Cold with a reason, preserving any genuine buying evidence. Distinguish “unscored” from “don't assert” for STOP and failures. |
| Duplicates 1–4; Ambiguous 2, 6 | Pin expected events, inbound rows, ordered sends and final owner. Process a scripted reply even if clarification was missed; report that miss separately. A final booking alone cannot prove the right conversation happened. Add one distinct-person control against false merges. |

SPEC 150–162: `has_budget` rewards a wrong currency or magnitude. Label amount, currency and normalized contact on representative cases. Keep failed predictions in accuracy and Hot-recall denominators; show missing predictions beside the 3×3 matrix. Report **Hot booking vs human rescue vs lost** separately (Ambiguous 3 is a correct rescue). Compare both variants on identical inputs, explain the choice and show one actual failure, cause, change and rerun.

## Walkthrough priority (product 10, documentation/demo 10)

Show Ambiguous 2 from clarification to booking, then a booking reply and the named sales owner's next action. Two near-identical links for Warm and Hot are weak evidence of a booking conversation. Give Hot a preference/confirmation turn or a simulated booking callback; never claim an unconfirmed slot. Show the human queue with reason, evidence and next step. Put the threshold, timing, cap and fallback rationale in the README; explicitly assign the brief §6 deliverables and §8 AI-use disclosure, which the build spec stops short of scheduling.
