# Reflection

**What worked.** The most valuable choice was letting the model only extract facts, while code scores, routes and sends approved templates.
- Prompt injection has fewer levers: there is no score field to set and no free-form reply to write. The extracted fields still influence decisions, so budget, timeline and authority must be quoted from the lead's own words. The other fields are not checked this way.
- Failures stayed visible. When v1 missed 32 of 52 Hot predictions across four runs, budget, authority and need were usually still extracted correctly; one label, `vendor_pitch`, was wrong. That made the root cause a single paragraph of prompt, not a rewrite.

**Limitations.**
- **The benchmark is small and synthetic.** There are 40 main cases plus 12 held-out ones, where one case is worth 2.5 to 8 points. Our own team wrote the main labels, and the prompt was tuned against them.
- **Some routing still hangs on a single label.** A hard-negative `lead_type` can park a lead without asking anything. Prompt v3 made this reliable across 4 runs, but at temperature 0 the model was still non-deterministic on vague one-liners.
- **Confidence is a hand-written heuristic and is not calibrated.**
- **Delivery and booking are simulated.** There is no real calendar or inbox, so booking conversion isn't measured.
- **Phone numbers are matched with a default country of +91.**
- **SQLite suits one process.** With many concurrent writers I'd consider Postgres or Supabase.

**Cost and latency.** qwen4-35b-a3b costs about $0.0001 per lead, with a median of 1.4 s and a 95th percentile of about 3.3 s. At 1,000 leads a month the model costs about $0.10. The cost that matters is human review time, which is why false handovers are a PRD metric.

The small models were the surprise:
- **lfm-3-1.7b** can't run with reasoning switched off. It cost 27× more, had a 38 s median latency, and reached only 75% accuracy, with 31 repairs and two token-limit failures. In a direct test, one lead needed about 6,900 completion tokens.
- **qwen3.5-9b** scored well, but its false sensitive flags blocked automation.

Small is not automatically cheap or fast when a model has to think its way to the schema.

**What I would do next.**
1. **Fine-tune a 1–2B model** on extraction only, with no reasoning. Use a few hundred synthetic examples labelled by qwen4 · v3 and kept separate from both test sets. Run it locally through Ollama. `LLM_BASE_URL` already points the client at any OpenAI-compatible endpoint, but a new model ID must first be added to the allowlist in `leadflow/llm.py`.
2. **Require a quoted supporting span** before parking a lead as a hard negative, and fall back to review when there isn't one.
3. **Grow the held-out set with real, consented, anonymised enquiries,** labelled by the business owner. Then calibrate confidence against those outcomes.
4. **Close the feedback loop.** Record human decisions on handovers and use the disagreements as new eval cases.
5. **Make it real end to end.** Add a real channel (WhatsApp sandbox or email), a real calendar booking callback, and Langfuse traces per decision.
