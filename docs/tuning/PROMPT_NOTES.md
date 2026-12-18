# v5 extraction prompt tuning

Basis: [v4 dev failures](v4-dev-failures.md), batches A and B on `eval/dataset.jsonl` (one run per model). These are changes to test, not measured gains. The prompts use the v4 extraction schema; Python still grounds evidence, scores, and routes. No blind sets or live model calls were used for this revision.

## Shared prompt: `extract_v5`

| Dev failure | Rule and why it generalizes |
|---|---|
| All six models confused service categories. Workflow automation looked like bespoke software, operational apps looked mobile, and explicit marketing or ordering was lost behind the word “site.” | Classify the main work requested: automating a process, building a business tool, delivering a mobile app, publishing a public site, taking product orders, or improving acquisition through digital marketing. The outcome and stated platform apply across industries and technologies. |
| Five models classified a bulk-style promotion as `vendor_pitch`. | Separate mass promotional or scam content from a genuine offer to do business with the recipient. Both can be unsolicited; the distinction is the substance and direction of the offer. |
| Three models marked a greeting or bare price question as `vague`. | Use `none` and a null `need` when the conversation identifies no project. Keep `vague` for an actual but underspecified service request. This preserves the difference between asking a price and stating a need, regardless of channel. |
| All six models missed `lead_type=complaint` for dissatisfaction with past work, even when the case reached human review. | Classify a grievance about work already underway or delivered as a complaint. A problem motivating new work is not enough. Keep the sensitive flags independent and don't treat the age of past work as a deadline. This applies to any ongoing or prior service. |
| Four models missed timing or put dates in the wrong urgency band. | Anchor calendar calculations to the receipt date of the turn containing the timing. Up to 28 days is `urgent`, 29–91 is `soon`, and 92 or more is `later`; explicit ASAP remains urgent. Recognize week and month units in Hinglish. These rules apply to any inbound date and avoid relying on the date of the eval run. |

## Model variants

Each file contains the shared prompt followed by a brief check, except `extract_v5_glm`, which is byte-for-byte identical to the shared prompt.

| Prompt | Residual failure targeted | Why the rule generalizes |
|---|---|---|
| `extract_v5_qwen4` | Missed explicit control over the project's budget when it appeared alongside a budget amount. | Extract personal approval authority independently of the money figure and quote the authority evidence. An approved amount alone does not establish who approves it. |
| `extract_v5_deepseek` | Dropped approval authority after a scheduling reply and preserved an obvious place-name typo. | Facts survive later turns that do not correct them. Normalize an unambiguous place name for `location` while preserving the original wording in evidence fields. |
| `extract_v5_glm` | No distinct residual pattern in the dev failures; its category and intent misses are covered by the shared prompt. | The identical file gives the eval a per-model name without introducing an unsupported rule. |
| `extract_v5_glmflash` | Treated an unsupported repair as in scope, added an unstated country, and inferred approval power from a team request. | Scope follows the work requested. Neither a team's stated preference nor external knowledge supplies missing authority or location facts. |
| `extract_v5_qwen9b` | Downgraded recognizable projects to `vague` and omitted places from mixed-language or earlier turns. | Need clarity depends on what the lead wants built, independently of commitment or budget. A stated place remains usable across languages and turns. |
| `extract_v5_lfm` | Over-labelled ordinary enquiries as complaints, missed usable timelines, and sometimes lost clear needs, budget, authority, or normalized location. | Require separate textual support for each sensitive flag and recheck concrete project facts across turns. The check covers informal and multilingual messages without requiring case-specific phrases. The v4 run also hit completion limits; the prompt asks for brief text values, but an eval must show whether truncation improves. |
