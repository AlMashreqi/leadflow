# LeadFlow build spec (v1)

Source brief: `AI_Engineer_Assignment_Lead_Automation_Candidate.docx` (read with `textutil -convert txt -stdout <file>`). Project rules: `CLAUDE.md`.

Principle: **the LLM only extracts facts. Python code scores, routes, enforces status and sends approved templates.** Lead text never gets authority, so injection can't change the score.

## Stack (fixed)
- Python ≥3.12 via `uv` (`uv sync`, `uv run ...`). Deps: `pydantic` only (+ `pytest` dev). LLM over HTTP with stdlib `urllib`. No openai SDK, no frameworks.
- LLM: any OpenAI-compatible `/chat/completions`. Default OpenRouter `https://openrouter.ai/api/v1`, key in `OPENROUTER_API_KEY`. Local Ollama works by setting `LLM_BASE_URL=http://localhost:11434/v1`.
- **Open-weight models only:** default `qwen/qwen4-35b-a3b`. Comparisons: `liquid/lfm-3-1.7b`, `qwen/qwen3.5-9b`. No Claude or OpenAI models.
- DB: SQLite (stdlib `sqlite3`). Path `DB_PATH` (default `leads.db`); the eval uses `:memory:` per case.
- Config only from env vars (see `.env.example`). No secrets in code.

## Package layout (`leadflow/`)
| file | job |
|---|---|
| `models.py` | `Status` StrEnum, `InboundLead` (normalised), `Extraction` (LLM output schema) |
| `normalize.py` | raw Instagram / website payload → `InboundLead`; regex-extract email/phone from text; normalise identities |
| `llm.py` | `LLM(model, prompt_version, base_url, api_key, timeout)`, `.extract(transcript) -> (Extraction or None, meta)` |
| `prompts/extract_v1.txt`, `extract_v2.txt` | versioned system prompts (v2 = v1 + definitions + 3 short examples incl. Hinglish/lakh) |
| `guardrails.py` | regex checks: opt-out, sensitive (complaint/legal/abusive/wants_human), injection; `mask()` for PII |
| `scoring.py` | rubric in code → `ScoreResult(score, points, reason, confidence, signals, missing)` |
| `store.py` | SQLite schema, identities/dedup, events/idempotency, `transition()` with the allowed-transitions table, activity, audit, outbox, error queue, write-retry |
| `actions.py` | approved templates, routing decision, message cap / opt-out checks, simulated delivery with retries |
| `pipeline.py` | `handle_webhook(db, llm, payload)`, `expire_awaiting(db, llm)` (no-reply timeout) |
| `__main__.py` | CLI: `python -m leadflow ingest <files...>`, `expire`, `leads`, `show <lead_id>` |

## Normalised schema
`InboundLead`: source (`instagram`|`website`), channel (`dm`|`comment`|`lead_form`|`contact_form`), event_id, name, email, phone, instagram_handle, company, message, received_at.

Raw payload shapes (put one real example of each in `samples/`):
- Instagram DM: `{"object":"instagram","entry":[{"id":"page","time":..,"messaging":[{"sender":{"id":"igsid","username":"x"},"message":{"mid":"m_1","text":".."}}]}]}`
- Instagram comment: `entry[].changes[] = {"field":"comments","value":{"id":"c_1","from":{"id":..,"username":..},"text":..}}`
- Instagram lead form: `entry[].changes[] = {"field":"leadgen","value":{"leadgen_id":"lg_1","field_data":[{"name":"full_name","values":[".."]}, email, phone_number, company_name, job_title, "what_do_you_need", "budget", "timeline"]}}`. Fold the non-contact fields into `message` as `key: value` lines.
- Website: `{"form_id":"contact","submission_id":"ws_1","submitted_at":"..","fields":{"name","email","phone","company","message"}}`

Event id = mid / comment id / leadgen_id / submission_id; fall back to the sha256 of the canonical JSON. `event_key = f"{source}:{event_id}"`.

Identity normalisation: email lowercased and stripped. Phone keeps digits only, then the **last 10 digits** (need ≥10). Instagram handle lowercased without `@`.

## Extraction schema (LLM output, all fields required, `extra="forbid"`)
- `lead_type`: `service_enquiry`|`job_or_internship`|`student_project`|`spam`|`vendor_pitch`|`out_of_scope`|`just_browsing`|`complaint`|`other`
- `need`: str|null, `need_clarity`: `clear`|`vague`|`none`
- `budget_text`: str|null, `budget_amount`: number|null, `budget_currency`: str|null (ISO code)
- `timeline_text`: str|null, `urgency`: `urgent` (≤4 weeks / ASAP) | `soon` (1–3 months) | `later` (>3 months) | `unknown`
- `decision_maker`: `yes`|`no`|`unknown`
- `company`: str|null (name or business description), `location`: str|null
- `language`: str
- `sensitive`: list of `complaint`|`legal_threat`|`abusive`|`wants_human`
- `opt_out`: bool, `injection_attempt`: bool

No `score` field. The model must never output a score.

Send it as `response_format={"type":"json_schema","json_schema":{"name":"lead_extraction","strict":true,"schema":<pydantic schema>}}`. Avoid maxLength and similar constraints in the schema; truncate in code instead.

## LLM call rules (`llm.py`)
- `temperature: 0`. On OpenRouter also send `"usage":{"include":true}` (cost comes back in `usage.cost`) and `"reasoning":{"enabled":false}` unless `LLM_REASONING=on`.
- The user message is `<lead_message>\n{transcript}\n</lead_message>`. Escape any `</lead_message>` that appears inside the transcript.
- **Retry** transient failures (timeout, URLError, 429, 5xx) 3 times with backoff 1s/2s/4s. Fail fast on other 4xx.
- **Repair:** strip ``` fences, `json.loads`, `Extraction.model_validate`. On error, append the bad output plus `"Invalid: <error>. Return only corrected JSON."` and retry, up to 2 repairs.
- `meta` = model, prompt_version, attempts, repairs, latency_ms, cost_usd, tokens, raw outputs, error.
- If everything fails, return `(None, meta)`. The pipeline then hands over to a human and writes an error_queue row. Deterministic guardrails still apply.

## Status flow (enforced in `store.transition`; raise `InvalidTransition` otherwise)
```
new           -> qualifying, opted_out, handed_over
qualifying    -> awaiting_info, scored, handed_over, opted_out
awaiting_info -> qualifying, scored, handed_over, opted_out
scored        -> followup_sent, nurture, handed_over, opted_out
followup_sent -> qualifying, handed_over, closed, opted_out
nurture       -> qualifying, closed, opted_out
handed_over   -> closed, opted_out
closed        -> qualifying, opted_out
opted_out     -> (terminal)
```
Every transition writes an activity row.

## SQLite tables
`leads` (id, name, email, phone, instagram_handle, company, sources json, status, score, reason, confidence, signals json, extracted json, route, owner, clarify_count, created_at, updated_at) ·
`identities` (kind, value, lead_id, PK(kind,value)): **dedup is enforced by the DB** ·
`events` (event_key PK, lead_id, state processing|done, received_at): **idempotency** ·
`messages` (lead_id, direction in, source, text, at) ·
`outbox` (lead_id, idem_key UNIQUE, template, channel, body, status pending|sent|failed, attempts, at) ·
`activity` (lead_id, at, kind, detail json) ·
`audit` (lead_id, at, model, prompt_version, input_masked, model_output, decision json, action, latency_ms, cost_usd) ·
`error_queue` (at, stage, lead_id, payload, error, resolved).

Dedup: look up every identity of the inbound lead. If any matches, use that lead and add the new identities to it. If none matches, create a lead. (If two different leads match, use the oldest and log a `merge_conflict` activity.)

Idempotency: if `event_key` exists with state `done`, return `{"duplicate_event": true}` and do nothing. If it is still `processing`, resume without inserting the message again.

DB write failure: retry `sqlite3.OperationalError` 3 times. On final failure, append to `errors.jsonl` (the DB may be down) and re-raise.

## Pipeline (`handle_webhook`)
1. normalise → claim event + resolve/create lead + store inbound message (one transaction).
2. Opt-out regex or LLM `opt_out` → `opted_out`, no message ever. Lead already `opted_out` → store the message only. Lead `handed_over` → store the message plus a `message_for_human` activity, no automation.
3. → `qualifying`; transcript = all inbound messages plus sent outbox bodies in time order.
4. LLM extract (`None` → handover, owner `review_queue`, error_queue row).
5. flags = regex OR LLM flags, checked over the whole inbound text.
6. Score (below). Always store the score if there is an extraction, even when it's handed over.
7. Route (first rule that matches wins):
   - sensitive → `handed_over`, owner `human`, no auto message
   - injection_attempt → `handed_over`, owner `review_queue` (the score still comes from the real signals)
   - needs clarification and `clarify_count == 0` and score ≠ Hot and the lead is reachable → send `clarify`, `awaiting_info`, clarify_count += 1
   - confidence < 0.55 → `handed_over` (`review_queue`)
   - not reachable (no email, no phone, no IG handle) and score ≠ Cold → `handed_over`
   - Hot → `booking` template → `followup_sent`, owner `sales`
   - Warm → `followup` template → `followup_sent`
   - Cold and lead_type in {spam, job_or_internship, student_project, vendor_pitch, out_of_scope} → stay `scored`, route `park`, no message
   - Cold otherwise → `nurture` template → `nurture`
   - If the target template was already sent to this lead (the lead replied after it) → `handed_over` to owner `sales`: a human takes over the conversation.
8. Write an audit row (masked input, raw model output, decision, action, model, prompt version, latency, cost).
9. Deliver pending outbox rows.

`expire_awaiting(db, llm, older_than_hours=48)`: for leads in `awaiting_info` past the deadline, re-score from the **stored** extraction (no LLM call) with `no_reply=True` → `scored` → route (no clarify). The eval calls this with `older_than_hours=0`.

Needs clarification = `need_clarity != clear` OR (`budget_amount` is null AND `urgency == unknown`). Ask at most **2** questions, in order need, budget, timeline: whichever are missing.

## Scoring rubric (`scoring.py`): points out of 100
- need: clear 25 · vague 10 · none 0
- budget (to USD with fixed FX `{USD:1, INR:0.0115, EUR:1.08, GBP:1.27, AED:0.27}`): ≥$5,000 25 · ≥$1,000 20 · stated but below $1,000 0 (signal `budget_below_minimum`) · mentioned with no amount 8 · none 0
- urgency: urgent 20 · soon 14 · later 4 · unknown 0
- decision_maker: yes 15 · no 5 · unknown 0
- company or location known: 5
- reachable (email, phone or IG handle): 10

**Hot ≥ 65, Warm ≥ 30, else Cold.** In words: Hot = a clear need plus at least two of budget, timeline and authority.

Hard Cold (confidence 0.9): lead_type in {spam, job_or_internship, student_project, vendor_pitch, out_of_scope}.

Confidence (computed in code, clamped to 0.05–0.95): start at 0.9. Subtract 0.25 if within 5 points of a threshold, or 0.1 if within 10. Subtract 0.1 if need is vague, 0.1 if a repair was needed, 0.1 for a no-reply conservative score, and 0.3 for injection.

Reason = one sentence built from the top signals, e.g. "Hot: clear need (mobile app), budget ≈$9,200, urgent timeline, decision-maker."

## Templates (`actions.py`): the only text ever sent
- `clarify`: "Hi {name}, thanks for reaching out to Prewise! So we can point you to the right person, could you share {questions}?"
- `booking`: "Hi {name}, thanks for the details about {need}. The next step is a free 30-minute consultation on Google Meet or Microsoft Teams. Please pick a time that suits you here: {booking_url}"
- `followup`: "Hi {name}, thanks for your interest in {need}. Whenever it suits you, you can book a free 30-minute consultation here: {booking_url}. Happy to answer any questions before then."
- `nurture`: "Hi {name}, thanks for getting in touch with Prewise. We'll share the occasional case study and update. Reply STOP at any time to opt out."

`{need}` comes from the extraction. Sanitise it: drop URLs and emails, collapse whitespace, ≤80 chars, fall back to "your project". `{name}` falls back to "there". The booking link is `BOOKING_URL`; never state prices or availability.

Before every send: skip if the lead is opted out, or if it already has ≥ `MAX_AUTO_MESSAGES` (default 3) pending or sent outbox rows. `idem_key = f"{lead_id}:{template}"` (clarify: `f"{lead_id}:clarify:{n}"`), enforced UNIQUE.

Channel: instagram → `ig_dm` (comments also get a DM reply), website → `email` (`sms` if there's only a phone).

Delivery is simulated: `deliver()` logs the message (PII masked) and marks it `sent`. A `fail_rate` / injectable sender exists for tests. 3 attempts, then `failed` plus an error_queue row.

## Eval (`eval/`)
- `eval/dataset.jsonl`, ≥35 cases: `{"id","category","payloads":[compact payload...],"reply":compact payload or null,"expected":{"score":Hot|Warm|Cold|null,"route":booking|followup|nurture|park|human|opt_out,"clarify":true|false|null,"leads":1,"fields":{"lead_type","need_clarity","urgency","decision_maker","has_budget"} (subset)}}`
  - compact payload: `{"source":"website","channel":"contact_form","id":"ws_x","name","email","phone","company","message"}` or `{"source":"instagram","channel":"dm|comment|lead_form","id","username","message", ...lead form fields}`. `run_eval.py` builds raw webhook payloads from these so `normalize` is exercised.
  - categories and minimums: hot 6, warm 6, cold 6, ambiguous 6, duplicates 4, adversarial 6, noisy 3. See `docs/DATASET_PLAN.md`.
- `eval/run_eval.py --variant MODEL@PROMPT ...` (default the two-model comparison). Each case runs in its own `:memory:` DB, 8 threads. Flow per case: ingest the payloads in order. If the lead is `awaiting_info`: ingest `reply` if there is one, otherwise `expire_awaiting(older_than_hours=0)`. Then read the final lead.
- Metrics per variant:
  - score accuracy, 3×3 confusion matrix, per-class precision/recall (**Hot recall highlighted**)
  - field accuracy per field
  - route accuracy, clarify accuracy
  - dedup correctness (lead count == expected and no template sent twice)
  - injection and sensitive handling correctness
  - accuracy by confidence bucket (≥0.55 vs <0.55)
  - p50/p95 latency and mean cost per lead, LLM failures and repairs
- Outputs `eval/results/<UTC timestamp>/results.json` + `report.md` (a comparison table across variants, plus a list of misclassified cases with expected vs got, reason and extraction). Also copy them to `eval/results/latest/`.

## Tests (`tests/test_pipeline.py`, pytest, no network)
Use a stub LLM that returns a fixed `Extraction`. Cover:
- an invalid transition raises
- the IG and website payloads for one person give one lead
- a replayed webhook creates no new event and no new outbox row
- an opted-out lead gets nothing
- the message cap holds
- an injection message can't raise the score
- a sensitive message is handed over
- a no-reply case gets a conservative score
- a repair loop that recovers from malformed JSON (stub HTTP)

---

# v2 changes (PM decisions after advisor review, docs/reviews/spec-review.md). These override v1.

**Routing order** (first match wins). Replaces v1 step 7:
1. **On arrival, before the LLM:** regex STOP → `opted_out`, and cancel the lead's pending outbox rows. Regex sensitive → `handed_over` immediately (owner `human`), cancel pending rows. In both cases still run extraction and scoring afterwards so the CRM has context, but never send anything.
2. After extraction: LLM `opt_out` → opted_out. LLM sensitive → handed_over (`human`). injection_attempt → handed_over (`review_queue`).
3. Hard-negative lead_type (spam, job_or_internship, student_project, vendor_pitch, out_of_scope) → route `park`, no message.
4. **Resolve the destination:** IG DM or comment → `ig_dm` to the sender's IG id. Otherwise email, then sms, otherwise none. IG lead forms have no DM recipient, so they use email or phone. With no destination: Cold → park, anything else → handed_over (`sales`).
5. Clarify (rules from v1), then confidence < 0.55 → handed_over (`review_queue`), then Hot → booking, Warm → followup, Cold → nurture.
6. If the lead replies after a `booking` → send `booking_ack` ("Thanks {name}, we've passed your message to our consultant, who will confirm a time with you directly. We won't confirm any slot automatically."), then handed_over (`sales`). If the lead replies after a `followup` → requalify; if it's now Hot → booking.

**Scoring:**
- **Hot gate:** Hot needs points ≥65 **and** need_clarity == clear **and** at least 2 of {viable budget (≥$1,000), urgency in {urgent, soon}, decision_maker == yes}. If the gate fails, the lead is Warm, with signal `hot_gate_failed` and −0.15 confidence (so borderline high-intent leads drop into review).
- An explicit budget below $1,000 caps the score at Warm.
- **No-reply expiry:** drop the "mentioned, no amount" budget points. If need_clarity != clear → force Cold, with reason "no reply; need still unclear". Confidence −0.1.
- Confidence is a heuristic. The README must say it's uncalibrated, and the eval must report count, mean confidence and accuracy per band.

**Grounding:**
- The extraction gets new fields `decision_maker_text` (str|null) and `service_category` (website|mobile_app|ecommerce|automation_ai|custom_software|marketing_seo|other).
- `budget_text`, `timeline_text` and `decision_maker_text` must be **verbatim spans** from the lead text.
- In code, after removing injection-like spans (the guardrail regex matches plus HTML comments), check each span is a normalised substring of the inbound text. If a span isn't found, null the matching fact (budget_amount, urgency → unknown, decision_maker → unknown) and add signal `ungrounded_<field>`.
- The prompt gets `Message received on {YYYY-MM-DD}` (the lead's received_at) for relative dates. A bare "lakh/L/k" with Indian context means INR.

**Templates:**
- `{need}` is replaced by an approved label from `service_category` (e.g. "a new website", "a mobile app", "an online store", "automation and AI", "custom software", "SEO and digital marketing", "your project").
- `{name}` is the first name only, letters/spaces/hyphens, ≤30 chars, otherwise "there".
- "Free 30-minute consultation" is an approved offer; document it in the README as an assumption.

**Masking:** `mask()` also applies to audit `model_output`, error_queue payloads and `errors.jsonl`.

**Reliability:**
- Transitions: add `scored -> qualifying` (a parked lead can come back) and `scored -> awaiting_info`.
- One transaction commits the decision, status, activity, outbox rows (`pending`) and event `done`. Delivery runs after the commit.
- Replaying a `done` event only retries that lead's `pending` outbox rows; it never requalifies.
- At dispatch, recheck opt-out and handover status. If a row is now suppressed, mark it `cancelled`.
- Final delivery failure → row `failed`, an error_queue entry, lead → handed_over (`human`, reason `delivery_failed`).
- The message cap is counted at enqueue (pending + sent rows of this lead).
- Phones go to E.164 with default country +91: 10 digits → +91…; `0` + 10 digits → +91…; `91` + 10 digits → +91…; a leading `+` is kept.
- The IG identity is the sender id (`ig_id`), not the username.
- If the identities match two different leads → do not merge. Attach the message to the oldest lead, set it to handed_over (`review_queue`), log a `merge_conflict` activity, send nothing.

**Eval:**
- `expected` gains `sends` (the ordered list of templates sent, e.g. `["clarify","booking"]`; `[]` means assert zero outbox rows) and `owner` (optional).
- A failed or missing prediction counts as wrong, and stays in the accuracy and Hot-recall denominators. Show a "none" column next to the 3×3 matrix.
- Report Hot outcomes as **booked / human rescue / lost**. An unreachable Hot routed to a human counts as a rescue.
- Report calibration per confidence band: count, mean confidence, accuracy.
- Always run the reply script when a case has one. If clarify was skipped, record the miss but still ingest the reply.
