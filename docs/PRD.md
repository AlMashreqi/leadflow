# LeadFlow: first response and sales handover

**Goal:** Respond quickly to likely buyers without making sales read every Instagram message and website submission. Today a person copies enquiries into a sheet, so a buyer can get two replies or be missed entirely.

The **owner or salesperson** needs one history and a clear next action. The **reviewer** needs to see why automation stopped and whether contact is safe. One person can cover both roles.

## What the prototype does

LeadFlow matches Instagram DMs, comments, lead forms and website submissions by email, phone or Instagram sender ID in SQLite. The model extracts facts; Python checks evidence, scores the lead and selects an approved message or human owner. Intake and delivery are simulated.

| Situation | Action and rationale |
|---|---|
| Missing detail | Ask up to two questions once for an eligible, reachable non-Hot lead if the need is unclear or both budget and timing are missing. After 48 hours without a reply to a sent clarification, `expire` re-scores; an unclear need forces Cold even at 30 or more points. |
| Hot | Requires 65+ points, a clear need and two of viable budget, near-term timing and approval authority. A known budget below $1,000 caps the label at Warm. Invite an eligible, reachable buyer to a free 30-minute Meet or Teams consultation; safety rules, low confidence or the message cap can suppress the invite. Unreachable Hot leads go to sales. Acknowledge a booking reply if allowed; sales confirms the time. |
| Warm or Cold | Eligible Warm leads get a personalized follow-up; a reply may qualify for a booking invitation. Unreachable Warm leads go to sales. Eligible reachable Cold leads may get one nurture message; hard negatives and unreachable Cold leads park after safety checks. Incorrectly extracted facts can downgrade a genuine buyer. |
| Safety exceptions | Stop requests cancel pending outreach and block future sends. Sensitive messages go directly to a person. Uncertain identity or suspected manipulation warrants review before contact. |

## How a person takes over

Find `status=handed_over` in `uv run python -m leadflow leads`. Use `uv run python -m leadflow show <lead_id>` for the masked conversation, score, confidence, send history and errors. Check audit flags too: the score reason alone may not explain the handover.

| Owner in CRM | Next action | Proposed time to accept |
|---|---|---|
| `human` | Prioritize complaints, threats, abuse and explicit requests for a person. Check delivery failures before attempting contact. | 15 staffed minutes |
| `sales` | Confirm bookings, continue conversations or check the original enquiry for missing contact details on Hot/Warm leads. | 30 staffed minutes |
| `review_queue` | Review low confidence, suspected injection, identity conflicts, blocked sends or extraction failures before releasing to sales. For ordinary reachable leads, confidence below 0.55 goes to review after the booking-reply and clarification rules; hard negatives and leads without a destination are routed first. | 2 staffed hours |

**Proposed SLA:** Check the queue every 10 minutes on weekdays, 09:00–18:00 IST, urgent first. The clock starts at handover and pauses outside coverage. LeadFlow assigns a role. The reviewer manually logs lead ID, assignee, acceptance time and next step, escalating overdue items to the owner. Further replies stay with the person.

## Success criteria

Review these **proposed targets** weekly over a rolling four weeks. The owner independently labels enquiries, including parked ones. Report counts with rates and mark empty groups “no cases.”

| Metric | Target | Measurement |
|---|---:|---|
| Speed to lead | ≥95% | Eligible first enquiries answered within 60 seconds / all eligible first enquiries. Use local intake and outbox send times. Missing sends fail. |
| Hot capture | ≥95% | Hot leads invited or accepted by sales within SLA / all owner-labelled Hot leads. Count once and report sales-only rescues separately. |
| Handover acceptance | ≥90% | Handovers accepted within SLA with a named person and next step / all handovers due. |
| False handover | ≤5% | Unnecessary escalations, including avoidable failures / all cases judged safe for automation. |
| Opt-out compliance | 100% | Stop requests suppressed with zero later automated sends across matched identities / all stop requests. Investigate any breach immediately. |

## Risks and limits

- **Missed buyers or excessive review:** audit parked enquiries and false sensitive flags. Check amounts against the original text; matching a quote does not guarantee correct currency conversion. Confidence is a heuristic.
- **Duplicate or inappropriate contact:** keep conflicting identities separate, recheck suppression at dispatch and cap automated messages at three per lead by default. Check the error queue and `errors.jsonl` after outages before replaying events.
- **Privacy:** use synthetic data only. Logs mask contact details, but the database retains raw messages. Access controls and retention rules are prerequisites for real customer data.

**Out of scope:** live channel delivery, calendar reservations, autonomous quotes or commitments, recurring nurture campaigns, a staffed inbox UI and automatic SLA enforcement.
