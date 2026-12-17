# Prompt pack

## Versions

| Version | Change and reason |
|---|---|
| [`extract_v1`](../leadflow/prompts/extract_v1.txt) | Baseline: extract facts from an untrusted transcript, use explicit unknowns, and quote evidence for budget, timing, and authority. This keeps qualification separate from sales decisions. |
| [`extract_v2`](../leadflow/prompts/extract_v2.txt) | Adds definitions and three examples, including Hinglish/lakh, a request for a quote, and an injected student-project message. These clarify intent, amounts and evidence where a bare schema is ambiguous. |
| [`extract_v3`](../leadflow/prompts/extract_v3.txt) | Adds two rules to v2: requests outside website, mobile app, e-commerce, automation/AI integration, custom software and SEO/digital marketing go to `out_of_scope`; `vendor_pitch` applies only when the sender is selling to us. This gives hardware repair a clear boundary and lets vague buyer requests such as “app chahiye” be clarified. |

Select with `PROMPT_VERSION` in the CLI or `--variant MODEL@PROMPT` in the eval. The audit records the model and prompt version; the eval report records prompt hashes.

## Extraction schema

All three prompt versions share the same [`Extraction` schema (`leadflow/models.py:39–64`)](../leadflow/models.py#L39-L64). All fields are required; only the fields listed as nullable may be `null`. The client sends the Pydantic JSON Schema in `response_format`, validates strict types and rejects extra fields. The schema accepts neither a score nor a free-form reply. The accepted facts and flags still influence Python's score and route.

| Fields | Allowed values |
|---|---|
| `lead_type` | `service_enquiry`, `job_or_internship`, `student_project`, `spam`, `vendor_pitch`, `out_of_scope`, `just_browsing`, `complaint`, `other` |
| `need`, `need_clarity` | Text or null; `clear`, `vague`, `none` |
| `budget_text`, `budget_amount`, `budget_currency` | Evidence text or null; finite number or null; currency text or null (the prompt requests ISO codes; the schema does not validate their format) |
| `timeline_text`, `urgency` | Evidence text or null; `urgent`, `soon`, `later`, `unknown` |
| `decision_maker_text`, `decision_maker` | Evidence text or null; `yes`, `no`, `unknown` |
| `service_category` | `website`, `mobile_app`, `ecommerce`, `automation_ai`, `custom_software`, `marketing_seo`, `other` |
| `company`, `location`, `language` | Company and location are text or null; language is text |
| `sensitive` | List from `complaint`, `legal_threat`, `abusive`, `wants_human` |
| `opt_out`, `injection_attempt` | Booleans |

## Untrusted input and grounding

- [`guardrails.py`](../leadflow/guardrails.py) checks inbound text and raw form fields for consent, sensitivity and injection signals. It removes recognised instruction spans and HTML comments from model input and identity extraction. [`llm.py`](../leadflow/llm.py) wraps the transcript in `<lead_message>` and escapes embedded closing delimiters. Dated inbound turns supply a reference for relative dates; business replies are context only.
- Only budget, timing and authority have quote checks. [`leadflow/scoring.py:20–38`](../leadflow/scoring.py#L20-L38) looks for each evidence span in cleaned inbound text after Unicode normalisation, case folding and whitespace collapsing. Failed checks clear the amount/currency or reset timing/authority to `unknown` and add `ungrounded_*`; a missing span for an already-unknown fact adds no signal. A matched quote does not verify the model's interpretation of the amount, date or authority.
- Code handles consent and sensitive messages first, then routes detected injection to review. [`actions.py`](../leadflow/actions.py) renders approved templates from validated categories, a restricted first name, and the configured link. It never forwards free-form model prose as a reply.
- All three prompt versions share the same repair instruction: `Invalid: {detail}. Return only corrected JSON.` ([`leadflow/llm.py:167`](../leadflow/llm.py#L167)). Invalid output gets up to two repairs. A final extraction failure enters the error queue and hands the lead to review unless a stronger safety decision already applies.
