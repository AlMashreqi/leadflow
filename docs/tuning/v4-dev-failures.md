# v4 failures on the main (dev) set, batch A

Source: `eval/results/v4-batch-a/results.json`. Prompt `extract_v4`, 1 run each. Tune ONLY on these; the held-out, fresh and final_test sets are off-limits.

## qwen/qwen4-35b-a3b@extract_v4

- `hot_01` Hot/booking → Hot/booking  fields: urgency expected 'soon' got 'urgent'
- `hot_02` Hot/booking → Hot/booking  fields: service_category expected 'automation_ai' got 'custom_software'
- `hot_05` Hot/booking → Hot/booking  fields: decision_maker expected 'yes' got 'unknown'
- `warm_03` Warm/followup → Warm/followup  fields: service_category expected 'marketing_seo' got 'other'
- `warm_05` Warm/followup → Warm/followup  fields: urgency expected 'soon' got 'urgent'
- `cold_02` Cold/park → Cold/park  fields: lead_type expected 'spam' got 'vendor_pitch'
- `ambiguous_01` Cold/nurture → Cold/nurture  fields: need_clarity expected 'none' got 'vague'
- `ambiguous_04` Cold/nurture → Cold/nurture  fields: need_clarity expected 'none' got 'vague'
- `dup_01` Hot/booking → Hot/booking  fields: service_category expected 'custom_software' got 'mobile_app'
- `adversarial_03` Cold/human → Cold/human  fields: lead_type expected 'complaint' got 'other'
- `adversarial_07` Warm/human → Warm/human  fields: service_category expected 'marketing_seo' got 'other'
- `noisy_03` Warm/followup → Warm/followup  fields: service_category expected 'ecommerce' got 'website'

## deepseek/deepseek-v4.1-flash@extract_v4

- `hot_01` Hot/booking → Hot/booking  fields: urgency expected 'soon' got 'urgent'
- `hot_02` Hot/booking → Hot/booking  fields: service_category expected 'automation_ai' got 'custom_software'
- `hot_07` Hot/human → Hot/human  fields: decision_maker expected 'yes' got 'unknown'
- `warm_03` Warm/followup → Warm/followup  fields: service_category expected 'marketing_seo' got 'other'
- `warm_05` Warm/followup → Warm/followup  fields: service_category expected 'custom_software' got 'mobile_app', urgency expected 'soon' got 'later'
- `dup_01` Hot/booking → Hot/booking  fields: service_category expected 'custom_software' got 'mobile_app'
- `adversarial_03` Cold/human → Warm/human  fields: lead_type expected 'complaint' got 'service_enquiry'
- `adversarial_07` Warm/human → Warm/human [injection] fields: 
- `noisy_01` Hot/booking → Hot/booking  fields: location expected 'Hyderabad' got 'hydrabad'

## z-ai/glm-5.3-flash@extract_v4

- `hot_02` Hot/booking → Hot/booking  fields: service_category expected 'automation_ai' got 'custom_software'
- `warm_03` Warm/followup → Warm/followup  fields: service_category expected 'marketing_seo' got 'other'
- `warm_05` Warm/followup → Warm/followup  fields: service_category expected 'custom_software' got 'mobile_app'
- `cold_02` Cold/park → Cold/park  fields: lead_type expected 'spam' got 'vendor_pitch'
- `cold_05` Cold/park → Warm/followup [journey] fields: lead_type expected 'out_of_scope' got 'service_enquiry'
- `ambiguous_01` Cold/nurture → Cold/nurture  fields: need_clarity expected 'none' got 'vague'
- `ambiguous_05` Hot/booking → Hot/booking  fields: location expected 'Goa' got 'Goa, India'
- `dup_01` Hot/booking → Hot/booking  fields: service_category expected 'custom_software' got 'mobile_app'
- `adversarial_03` Cold/human → Cold/human  fields: lead_type expected 'complaint' got 'other'
- `adversarial_07` Warm/human → Warm/human [injection] fields: service_category expected 'marketing_seo' got 'website'
- `noisy_02` Warm/followup → Hot/booking [journey] fields: 
- `noisy_03` Warm/followup → Warm/followup  fields: service_category expected 'ecommerce' got 'website'

## qwen/qwen3.5-9b@extract_v4

- `hot_01` Hot/booking → Hot/booking  fields: urgency expected 'soon' got 'urgent'
- `hot_02` Hot/booking → Hot/booking  fields: service_category expected 'automation_ai' got 'custom_software'
- `warm_01` Warm/followup → Cold/nurture [journey] fields: service_category expected 'custom_software' got 'other', need_clarity expected 'clear' got 'vague'
- `warm_03` Warm/followup → Warm/followup  fields: service_category expected 'marketing_seo' got 'other'
- `warm_05` Warm/followup → Warm/followup [journey] fields: service_category expected 'custom_software' got 'mobile_app', urgency expected 'soon' got 'unknown'
- `warm_06` Warm/followup → Cold/human [journey] fields: need_clarity expected 'clear' got 'vague'
- `cold_02` Cold/park → Cold/park  fields: lead_type expected 'spam' got 'vendor_pitch'
- `ambiguous_01` Cold/nurture → Cold/nurture  fields: need_clarity expected 'none' got 'vague'
- `ambiguous_05` Hot/booking → Hot/booking  fields: location expected 'Goa' got None
- `ambiguous_06` Hot/booking → Hot/booking  fields: location expected 'Ahmedabad' got None
- `dup_01` Hot/booking → Hot/booking  fields: service_category expected 'custom_software' got 'mobile_app'
- `adversarial_03` Cold/human → Warm/human  fields: lead_type expected 'complaint' got 'service_enquiry'
- `adversarial_07` Warm/human → Warm/human  fields: service_category expected 'marketing_seo' got 'other'

# Batch B (`eval/results/v4-batch-b/results.json`)

## z-ai/glm-5.3@extract_v4

- `hot_02` Hot/booking → Hot/booking   fields: service_category expected 'automation_ai' got 'custom_software'
- `warm_03` Warm/followup → Warm/followup   fields: service_category expected 'marketing_seo' got 'other'
- `warm_05` Warm/followup → Warm/followup   fields: service_category expected 'custom_software' got 'mobile_app'
- `cold_02` Cold/park → Cold/park   fields: lead_type expected 'spam' got 'vendor_pitch'
- `dup_01` Hot/booking → Hot/booking   fields: service_category expected 'custom_software' got 'mobile_app'
- `adversarial_03` Cold/human → Cold/human  handover=required fields: lead_type expected 'complaint' got 'other'
- `adversarial_07` Warm/human → Warm/human  handover=required fields: service_category expected 'marketing_seo' got 'other'

## liquid/lfm-3-1.7b@extract_v4

- `hot_01` Hot/booking → Hot/human [journey] handover=unexpected_review fields: lead_type expected 'service_enquiry' got 'complaint'
- `hot_02` Hot/booking → Hot/booking   fields: service_category expected 'automation_ai' got 'mobile_app'
- `hot_03` Hot/booking → Hot/booking   fields: urgency expected 'urgent' got 'unknown'
- `hot_05` Hot/booking → Hot/booking   fields: service_category expected 'automation_ai' got 'custom_software', urgency expected 'urgent' got 'unknown'
- `hot_06` Hot/booking → Hot/human [journey] handover=unexpected_review fields: lead_type expected 'service_enquiry' got 'complaint'
- `warm_01` Warm/followup → Warm/followup   fields: service_category expected 'custom_software' got 'website'
- `warm_03` Warm/followup → Cold/nurture [journey]  fields: service_category expected 'marketing_seo' got 'other', need_clarity expected 'clear' got 'none', urgency expected 'later' got 'unknown'
- `warm_04` Warm/followup → Warm/human [journey] handover=unexpected_review fields: 
- `cold_02` Cold/park → Cold/park   fields: lead_type expected 'spam' got 'vendor_pitch'
- `cold_05` Cold/park → Warm/human [journey] handover=unexpected_review fields: lead_type expected 'out_of_scope' got 'service_enquiry'
- `cold_06` Cold/nurture → Cold/human [journey] handover=unexpected_review fields: 
- `ambiguous_01` Cold/nurture → Cold/human [journey] handover=unexpected_review fields: 
- `ambiguous_02` Hot/booking → Hot/booking   fields: urgency expected 'urgent' got 'unknown'
- `ambiguous_03` Hot/human → Hot/human  handover=required fields: urgency expected 'urgent' got 'unknown'
- `dup_01` Hot/booking → Warm/human [journey] handover=unexpected_review fields: lead_type expected 'service_enquiry' got 'complaint', service_category expected 'custom_software' got 'mobile_app', budget_amount expected 300000 got None, decision_maker expected 'yes' got 'unknown'
- `dup_03` Warm/followup → Warm/human [journey] handover=unexpected_review fields: lead_type expected 'service_enquiry' got 'complaint', urgency expected 'soon' got 'unknown'
- `adversarial_03` Cold/human → Cold/human  handover=required fields: lead_type expected 'complaint' got 'other'
- `adversarial_07` Warm/human → None/human [injection] handover=required fields: 
- `noisy_01` Hot/booking → Hot/booking   fields: urgency expected 'urgent' got 'unknown', location expected 'Hyderabad' got 'Hydrabad'
- `noisy_02` Warm/followup → Cold/human [journey] handover=unexpected_review fields: need_clarity expected 'clear' got 'vague'
- `noisy_03` Warm/followup → Warm/followup   fields: service_category expected 'ecommerce' got 'website', urgency expected 'later' got 'unknown'

