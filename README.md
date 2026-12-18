# LeadFlow

LeadFlow captures Instagram-style DMs, comments and lead forms, plus website submissions, into a local CRM. An LLM extracts facts from the conversation. Python deduplicates contacts, validates evidence, scores the lead, and decides whether to clarify, invite, follow up, nurture, park, or hand over.

## Setup and run

Use [uv](https://docs.astral.sh/uv/) and Python 3.12 or later. The project uses the Python standard library and Pydantic; pytest is a development dependency.

```sh
uv sync
```

OpenRouter reads `OPENROUTER_API_KEY` from the environment. If you have not already exported it, enter it without echoing it in Bash or Zsh:

```sh
printf 'OpenRouter API key: '
IFS= read -rs OPENROUTER_API_KEY
printf '\n'
export OPENROUTER_API_KEY
```

Run these commands from the repository root:

```sh
# Ingest one or more synthetic webhook payload files.
uv run python -m leadflow ingest samples/website.json
uv run python -m leadflow leads
uv run python -m leadflow show 1  # Use the ID returned by ingest or leads.
uv run python -m leadflow expire  # Process eligible unanswered clarifications.
uv run python -m leadflow recover  # List interrupted claims and drain eligible pending sends.

# Run offline tests; no API key required.
uv run pytest -q

# Run the end-to-end eval against OpenRouter.
uv run python -m eval.run_eval --dataset eval/dataset.jsonl \
  --variant qwen/qwen4-35b-a3b@extract_v3
```

`DB_PATH` defaults to `leads.db`. The default model and prompt are `qwen/qwen4-35b-a3b` and `extract_v3`, the configuration chosen by the evaluation. See [`.env.example`](.env.example) for the base configuration and [`leadflow/llm.py`](leadflow/llm.py) for endpoint, timeout, and completion-budget settings. `BOOKING_URL` defaults to a placeholder on `example.com`.

[`eval/run_eval.py`](eval/run_eval.py) runs each scenario in a fresh in-memory SQLite database. Pass `--dataset PATH` for another dataset in the same JSONL format, add `--variant` for comparisons, and use `--repeat N` to measure run-to-run variation. Results are written to `eval/results/<UTC timestamp>/` and `eval/results/latest/`.

## Architecture at a glance

[`normalize.py`](leadflow/normalize.py) turns webhook payload files into one schema. [`store.py`](leadflow/store.py) claims event IDs and resolves lead identities. [`pipeline.py`](leadflow/pipeline.py) applies safety rules, calls the schema-validated extractor in [`llm.py`](leadflow/llm.py), then uses [`scoring.py`](leadflow/scoring.py) and [`actions.py`](leadflow/actions.py) to decide and record delivery. An outbox separates the committed decision from delivery. The CRM holds contact details and inbound history; audit and error records mask known contact details, and delivery logs record template and lead IDs.

## Assumptions and trade-offs

| Decision | Why |
|---|---|
| **Hot ≥65 with a clear need and two of viable budget, near-term timing, or authority; Warm ≥30 otherwise; Cold below 30.** A known budget below $1,000 caps the label at Warm. An unclear need after no-reply expiry forces Cold even at 30 or more points. | A concrete project matters more than contact details. The gate prioritises leads with evidence of readiness while preserving Hot recall for prospects who have not disclosed a budget. The budget floor reflects a project-services sales motion. |
| **One clarification round, at most two questions.** Ask when a reachable, non-Hot lead lacks a clear need or both a budget amount and a known timeline, after safety and hard-Cold checks. Ask in need, budget, timeline order. | A short question gives incomplete enquiries a chance to qualify without creating a long automated conversation. |
| **Expire 48 hours after a clarification is sent.** `expire` re-scores the stored facts without another LLM call. | Two days gives the lead time to respond. Unanswered questions should not count as positive buying evidence. |
| **At most three pending or sent automatic messages per lead** by default (`MAX_AUTO_MESSAGES`). Opt-outs stop delivery and cancel pending rows. | The cap accommodates clarification, an invitation, and a booking acknowledgement while limiting follow-up pressure. |
| **Confidence below `0.55` goes to review** for ordinary reachable leads after the booking-reply and clarification rules. Hard negatives and leads without a destination are routed first. Confidence is an **uncalibrated heuristic**, not a probability. | Review catches fragile decisions, especially near score cutoffs or after repairs. |
| **A free 30-minute Google Meet or Microsoft Teams consultation is an approved offer assumed for the demo.** | It gives qualified leads a useful next step without inventing prices or availability. A reply to a booking invitation can trigger an acknowledgement and sales handover; there is no calendar integration or automatic slot confirmation. |
| **Delivery is simulated and runs immediately after the decision commits.** Instagram DMs and comments use the sender ID; otherwise use email then SMS. | The demo exercises consent, templates, replay and delivery failures with synthetic data, without Meta, email, SMS or calendar credentials. No message is actually sent. |
| **SQLite instead of Supabase.** | An embedded CRM needs no hosted database credentials and supports transactions, unique keys and isolated eval runs. This is a local, single-process demo rather than a shared hosted CRM. |
| **Open-weight models only.** OpenRouter is the default OpenAI-compatible endpoint; the client allows configured open-weight model IDs. | The team can compare extraction quality and cost while keeping a path to self-hosted inference. The same Python scoring and routing rules apply across models. |
| **Fixed currency rates and a `+91` default for local phone numbers.** | The rates keep the rubric repeatable; the default country matches the India-oriented examples. International numbers with a leading `+` retain their country code. |
| **Bounded recovery.** Extraction uses temperature 0, a strict schema, up to three transient retries and two output repairs. SQLite retries `sqlite3.OperationalError` three times, then records a masked error in `errors.jsonl` and re-raises; other exceptions roll back and propagate. Delivery has up to three attempts. | A constrained extraction request and bounded recovery handle recoverable failures without leaving the workflow retrying indefinitely. Exhausted failures are recorded for investigation. |

## Documentation

- [Architecture, failure paths and status transitions](docs/ARCHITECTURE.md)
- [Scoring rubric](docs/SCORING_RUBRIC.md)
- [Prompt pack and Extraction schema](docs/PROMPTS.md)
- [Four-minute demo walkthrough](docs/DEMO.md)
- [Specification](docs/SPEC.md), [dataset plan](docs/DATASET_PLAN.md), and [implementation interpretations](docs/DEVIATIONS.md)
- [Evaluation report and failure analysis](docs/EVAL_REPORT.md), [mini PRD](docs/PRD.md), [reflection](docs/REFLECTION.md)
- Raw eval reports: [Qwen4 prompt comparison](eval/results/qwen4-prompt-comparison/report.md), [small-model comparison](eval/results/small-models-v3/report.md), [held-out set](eval/results/heldout/report.md)
- Agent reviews: [docs/reviews/](docs/reviews/)

## AI assistance disclosure

AI coding agents built this project under my direction. I chose the stack, the open-weight-only model policy and the "LLM extracts, code decides" design, and I reviewed the results. The roles were:

- **Claude Code (Claude Opus 5.5), project manager.** Wrote `docs/SPEC.md` and `docs/DATASET_PLAN.md` (including the ground-truth labels). Ran every live OpenRouter call and eval. Diagnosed the v1 `vendor_pitch` failure, the run-to-run variance and the Liquid token-budget issue. Wrote `docs/EVAL_REPORT.md` and `docs/REFLECTION.md`.
- **GPT-6.2 Sol (via OpenCode), implementer.** Wrote `leadflow/`, `tests/`, `eval/run_eval.py`, `eval/dataset.jsonl` (from the plan), the prompt versions, the README body and the rubric, prompt and architecture docs.
- **GPT-6.3 Astra (via OpenCode), advisor.** Reviewed the spec, the code and the eval (`docs/reviews/`); its code review found 8 reproduced bugs, all fixed with regression tests. Wrote the held-out set `eval/heldout.jsonl` and `docs/PRD.md`.

The lead pipeline itself uses only open-weight models (Qwen, Liquid).

## Evaluation summary

The chosen configuration is **`qwen/qwen4-35b-a3b` with prompt `extract_v3`**. Over 4 runs on the 40-scenario benchmark it scored:
- **Score accuracy:** 97.5% (no variation across runs)
- **Hot recall:** 100%
- **Correct journeys:** 40/40 (route, ordered templates, clarification, and owner where specified, all correct)
- **Latency:** about 1.4 s median per lead
- **Cost:** about $0.0001 per lead

On the 12-case held-out set written by the advisor, v3 scored 100% on all three. v2 also reached 100% Hot recall, but only 91.7% score accuracy and 91.7% correct journeys.

| Variant | Score acc. | Hot recall | Journeys | Cost/lead |
|---|---:|---:|---:|---:|
| qwen4-35b-a3b · v1 | 45.6% | 38.5% | 41.9% | $0.00008 |
| qwen4-35b-a3b · v2 | 95.0% | 100% | 94.4% | $0.00009 |
| **qwen4-35b-a3b · v3** | **97.5%** | **100%** | **100%** | **$0.00010** |
| qwen3.5-9b · v3 | 95.0% | 92.3% | 32.5% | $0.00015 |
| lfm-3-1.7b · v3 | 75.0% | 69.2% | 22.5% | $0.00267 |
| deepseek-v4.1-flash · v3 | 100% | 100% | 100% | $0.00017 |
| glm-5.3-flash · v3 | 95.0% | 100% | 93.8% | $0.00049 |
| glm-5.3 · v3 | 100% | 100% | 57.5% | $0.0043 |

The v1 → v2 jump is the main failure-analysis story. Prompt v1 never said which side of a deal each `lead_type` describes. Across four runs, 19 to 22 of 27 real buyers were labelled `vendor_pitch` and parked, which caused all 32 missed Hot predictions. Budget, authority and need were usually extracted correctly.

Larger models were also tested. DeepSeek V4.1 Flash is perfect on the main set, but on the two blind sets its Hot recall drops to 73–75%. GLM-5.3 flags most ordinary leads as sensitive, so they go to human review. qwen4 v3 is the only model at 100% Hot recall on all three sets.

**Update:** two later changes made the models more comparable. Replacing the sensitive-flags list with yes/no fields (prompt v4) fixed the GLM and qwen3.5-9b over-flagging. Per-model prompts (v5) were then tuned on the main set only. On a 20-case test set frozen before tuning, **DeepSeek V4.1 Flash with its v5 prompt scored 100% / 100% / 20/20**, and qwen4 v3 scored 95% / 100% / 17/20. That's a single run, so the default stays qwen4 v3 until repeated runs confirm it. See the eval report.

For the confusion matrix, field accuracy, how Hot recall is protected, the full failure analysis and the limitations, see **[docs/EVAL_REPORT.md](docs/EVAL_REPORT.md)**. The PRD is in [docs/PRD.md](docs/PRD.md) and the reflection in [docs/REFLECTION.md](docs/REFLECTION.md).
