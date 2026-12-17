# Architecture

LeadFlow ingests one webhook delivery per JSON payload through [`leadflow/__main__.py`](../leadflow/__main__.py) or the [`handle_webhook`](../leadflow/pipeline.py) function. [`samples/`](../samples/) contains the four synthetic source shapes. There is no webhook server or live delivery integration.

```mermaid
flowchart TD
    IG["Instagram DM, comment, lead form"] --> N["Normalise payload and contact identities"]
    WEB["Website contact form"] --> N
    N --> C["SQLite transaction: claim event, resolve identity, store inbound"]
    C -->|New or resumable event| G["Guardrails: opt-out, sensitive content and injection"]
    C -->|Completed replay| D["Dispatch pending rows only"]
    C -->|Conflicting identities without STOP| H["Handover: human, sales or review queue"]
    C -->|Conflicting identities with STOP| S
    G -->|Opted out or sensitive| S["Set protected status; cancel pending sends"]
    G -->|Normal qualification| L["LLM extraction with strict schema"]
    S -->|Extract context when eligible| L
    L -->|Transient HTTP error: retry with backoff| L
    L -->|Malformed or invalid JSON: up to two repairs| L
    L -->|Extraction exhausted| Q["SQLite error queue"]
    L -->|Final failure: keep safety decision or review| R
    L -->|Opt-out: keep previous qualification| R
    L -->|Validated extraction for qualification| E["Ground budget, timing and authority in cleaned inbound text"]
    E --> P["Apply Python scoring rubric"]
    P --> R["Route: opt out, hand over, park, clarify, book, follow up or nurture"]
    R --> T["Commit status, audit, event completion and any pending outbox row"]
    T -->|Handover decision: ownership recorded| H
    T -->|Message queued| D
    D -->|Consent or handover suppresses send| X["Cancel pending row"]
    D -->|Inbound event still being processed| W["Leave row pending"]
    D -->|Allowed| O["Simulated delivery: mark sent"]
    D -->|Error: retry up to three total attempts| D
    D -->|Final delivery failure: mark failed| Q
    D -->|Final delivery failure: assign human| H
    O -->|Clarification unanswered for 48 hours| U["Expire command: load stored extraction"]
    U --> P
    C -.->|SQLite OperationalError exhausts retries| F["Append masked error to errors.jsonl; re-raise"]
    T -.->|SQLite OperationalError exhausts retries| F
    D -.->|SQLite OperationalError exhausts retries| F
```

- **Identity and event keys.** [`normalize.py`](../leadflow/normalize.py) lowercases emails, normalises phones to E.164, and uses the Instagram sender ID as the identity on that channel. [`store.py`](../leadflow/store.py) uses unique identity and event keys. A processing replay resumes without storing the inbound twice. When identities conflict, the records stay separate and the oldest receives the message; conflicting STOP also suppresses the other matched records.
- **Decision and delivery.** [`pipeline.py`](../leadflow/pipeline.py) applies safety checks before extraction, and [`actions.py`](../leadflow/actions.py) rechecks the current lead status at dispatch. An opt-out preserves the last qualification and cancels pending sends. A booking acknowledgement for a sales handover is the only handover send exception; an intervening opt-out or sensitive message cancels it. Previously handed-over leads check consent without resuming automated sales.
- **Routing order.** Hard negatives and leads without a destination are routed before the confidence check. For other reachable leads, confidence below `0.55` routes to review after the booking-reply and clarification rules. On no-reply expiry, an unclear need forces Cold even at 30 or more points.
- **Audit and failure.** SQLite records status changes, masked transcript/model output, decision, prompt version, and any reported usage. [`llm.py`](../leadflow/llm.py) retries transient failures three times with 1/2/4-second backoff. Final LLM and delivery failures create `error_queue` rows. [`store.py`](../leadflow/store.py#L90-L109) retries `sqlite3.OperationalError` three times, then appends a masked error to `errors.jsonl` and re-raises. Other exceptions roll back and propagate.

## Status transitions

[`Store.transition()`](../leadflow/store.py) enforces the edges below and records an activity for each change. `park` is a route whose status stays `scored`; `opted_out` is terminal. `closed` is supported by the transition rules but is not an automated sales route or CLI command.

```mermaid
stateDiagram-v2
    [*] --> new
    new --> qualifying
    new --> handed_over
    new --> opted_out
    qualifying --> awaiting_info
    qualifying --> scored
    qualifying --> handed_over
    qualifying --> opted_out
    awaiting_info --> qualifying
    awaiting_info --> scored
    awaiting_info --> handed_over
    awaiting_info --> opted_out
    scored --> qualifying
    scored --> awaiting_info
    scored --> followup_sent
    scored --> nurture
    scored --> handed_over
    scored --> opted_out
    followup_sent --> qualifying
    followup_sent --> handed_over
    followup_sent --> closed
    followup_sent --> opted_out
    nurture --> qualifying
    nurture --> handed_over
    nurture --> closed
    nurture --> opted_out
    handed_over --> closed
    handed_over --> opted_out
    closed --> qualifying
    closed --> opted_out
    opted_out --> [*]
```
