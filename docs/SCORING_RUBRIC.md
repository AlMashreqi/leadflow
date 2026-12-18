# Scoring rubric

[`leadflow/scoring.py`](../leadflow/scoring.py) scores validated facts on a 100-point scale. The LLM supplies facts; the workflow owns the score and action.

| Signal | Points |
|---|---:|
| Need | Clear **25**, vague **10**, none **0** |
| Budget, converted to USD | At least **$5,000: 25**; **$1,000–<$5,000: 20**; explicit **<$1,000: 0**; grounded budget mention without a usable USD amount **8**; no mention or an explicitly negative/undecided budget **0** |
| Urgency | ASAP or within four weeks **20**; one to three months **14**; over three months **4**; unknown **0** |
| Decision-maker | Yes **15**, no **5**, unknown **0** |
| Company or location | Either known **5**, otherwise **0** |
| Reachable | An available Instagram DM, email, or SMS destination **10**, otherwise **0** |

Fixed USD multipliers: USD `1`, INR `0.0115`, EUR `1.08`, GBP `1.27`, AED `0.27`. An amount in an unsupported or missing currency cannot earn viable-budget points. A contradictory or unconvertible amount that could change a Hot decision goes to review.

**Cold** is below 30. **Warm** is 30–64, or 65+ without a passing Hot gate. **Hot** requires 65+, a clear need, and at least **two** of: viable budget (≥$1,000), urgency `urgent` or `soon`, and authority `yes`. An explicit budget below $1,000 caps the label at Warm. A reachable prospect with a clear need, urgent timeline and approval authority can still reach Hot without naming a budget (25 + 20 + 15 + 10 = 70).

**Hard Cold:** `spam`, `job_or_internship`, `student_project`, `vendor_pitch`, and `out_of_scope` score 0 with confidence 0.90. They park unless an earlier safety rule requires opt-out or handover. Score alone never overrides a safety decision or the need for a valid destination.

**No reply:** 48 hours after a clarification was sent, `expire` re-scores the stored extraction. A budget mention without a usable amount no longer earns points. If the need is still unclear, the result is forced to Cold even at 30 or more points, with reason `no reply; need still unclear`. The workflow does not send a second clarification.

**Confidence is uncalibrated.** For leads other than hard-Cold types, start at 0.90 and subtract:

- **0.25** within five points of either threshold, otherwise **0.10** within ten points.
- **0.10 each** for a vague need, an LLM repair, or no-reply scoring.
- **0.15** if the points reach 65 but the Hot gate fails; **0.30** for detected injection.

Clamp to 0.05–0.95 and round to two decimals. For ordinary reachable leads, confidence below 0.55 goes to review after the booking-reply and clarification rules. Hard negatives and leads without a destination are routed first. Store the score, reason and signals so a person can see what drove the decision.

For a services business, a defined project and delivery window are more useful than a completed form. The rubric reserves the sales team's time for actionable work, recognises incomplete but promising enquiries, and avoids treating employment, pitches or unsupported work as opportunities.
