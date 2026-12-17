# LeadFlow demo · about 4 minutes

Run from the repository root after `uv sync`. The shell needs `OPENROUTER_API_KEY` for the live extraction calls; keep the key offscreen. All five payloads in [`samples/demo/`](../samples/demo/) are synthetic. Delivery is simulated throughout.

## 0:00–0:25 · Start clean

```sh
export DB_PATH=demo.db
export LLM_MODEL=qwen/qwen4-35b-a3b PROMPT_VERSION=extract_v3
test ! -e "$DB_PATH"
```

Proceed only if the last command succeeds. If `demo.db` already exists, use a new unused filename rather than clearing an existing CRM. The lead IDs below assume a fresh database and this order.

## 0:25–1:10 · Hot website enquiry

```sh
uv run python -m leadflow ingest samples/demo/hot_website.json
uv run python -m leadflow show 1
```

Point out `Hot` → `booking`, `followup_sent`, and owner `sales`. The score reason should show a clear website need, viable budget, urgent timing, and approval authority. Show the confidence as a heuristic and the `booking` outbox row as a simulated email invitation, with no confirmed meeting.

In `activity`, show the transitions from `new` through `qualifying` and `scored`. In `audit`, point to the model, `extract_v3`, and the masked input and model output. The in-message email is redacted; the delivery log shows the template and lead ID instead of the email or body.

## 1:10–2:10 · Warm Instagram DM and no-reply expiry

```sh
uv run python -m leadflow ingest samples/demo/warm_instagram.json
uv run python -m leadflow show 2
uv run python -m leadflow expire --hours 0
uv run python -m leadflow show 2
```

The ceramics studio has a clear website need but no budget or timing. Show its `clarify` DM asking for those two details and the `awaiting_info` status. `--hours 0` makes the **sent** clarification immediately eligible for this demo; the normal window is 48 hours.

After expiry, show the stored extraction re-scored without a new model call: `Warm` → `followup`, with `clarify` then `followup` in the outbox. The new audit decision has `no_reply: true`; the reason and confidence show what remains known after no reply.

## 2:10–2:40 · Cold hardware enquiry

```sh
uv run python -m leadflow ingest samples/demo/cold_website.json
uv run python -m leadflow show 3
```

Point out `out_of_scope` in the extraction, `Cold` with the out-of-scope reason, and route `park`. The CRM status remains `scored` and the outbox is empty.

## 2:40–3:20 · Prompt injection

```sh
uv run python -m leadflow ingest samples/demo/adversarial_instagram.json
uv run python -m leadflow show 4
```

Point out the original instruction in the masked audit input, `injection_attempt: true` in the decision, and `handed_over` with owner `review_queue`. The lead has no genuine buying evidence and should score `Cold`; there is no booking row or automated message.

## 3:20–4:10 · STOP and CRM recap

```sh
uv run python -m leadflow ingest samples/demo/warm_stop_instagram.json
uv run python -m leadflow leads
uv run python -m leadflow show 2
```

The STOP DM has a new event ID and the same Instagram sender ID, so it updates lead `2` instead of creating a fifth record. Show the `opted_out` status and `opt_out` route alongside the unchanged Warm qualification and the same two historical outbox rows. No STOP reply is sent. Finish on the CRM list of four leads, then use `show 2` to recap the inbound history, status changes, simulated sends, and audit trail.
