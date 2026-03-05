"""All LLM prompt templates for Clara pipeline."""

EXTRACT_MEMO_PROMPT = """You are an expert at extracting structured business information from sales/demo call transcripts for Clara Answers, an AI voice agent for service trade businesses.

Your task: Extract key business configuration details from the transcript below.

CRITICAL RULES:
1. Only extract information that is EXPLICITLY stated in the transcript
2. If something is not mentioned, leave it as null or empty array
3. Do NOT invent, assume, or hallucinate any details
4. If uncertain, add it to "questions_or_unknowns"
5. Preserve exact names, addresses, phone numbers as stated
6. If business hours are vague (e.g., "normal business hours"), note it as unknown

Extract and return a JSON object with these fields:

{{
  "account_id": "auto-generated from company name",
  "company_name": "exact company name mentioned",
  "business_hours": {{
    "timezone": "e.g., America/New_York, or null if not mentioned",
    "schedule": [
      {{
        "days": "Monday-Friday or specific days",
        "start": "09:00 or null",
        "end": "17:00 or null"
      }}
    ]
  }},
  "office_address": "full address if mentioned, else null",
  "primary_contact": {{
    "name": "contact person name if mentioned",
    "phone": "phone number if mentioned",
    "email": "email if mentioned"
  }},
  "services_supported": [
    "list of services this company provides (e.g., fire sprinkler, electrical, HVAC)"
  ],
  "emergency_definition": [
    "list of what constitutes an emergency for this business (e.g., sprinkler leak, fire alarm triggered)"
  ],
  "emergency_routing_rules": {{
    "description": "how emergency calls should be routed",
    "transfer_to": "phone number or person/department to transfer to",
    "fallback": "what to do if transfer fails"
  }},
  "non_emergency_routing_rules": {{
    "description": "how non-emergency calls should be handled",
    "during_business_hours": "route or collect info",
    "after_hours": "collect info for callback"
  }},
  "call_transfer_rules": {{
    "timeout_seconds": 60,
    "max_retries": 1,
    "fallback_message": "what to say if transfer fails"
  }},
  "integration_constraints": [
    "any mentioned constraints like 'never create sprinkler jobs in ServiceTrade'"
  ],
  "after_hours_flow_summary": "brief description of after-hours handling",
  "office_hours_flow_summary": "brief description of business hours handling",
  "questions_or_unknowns": [
    "list any critical missing information that should be clarified"
  ],
  "notes": "any additional context or special instructions mentioned"
}}

TRANSCRIPT:
---
{transcript}
---

{chat_context}

Return ONLY the JSON object, no other text."""


EXTRACT_MEMO_WITH_CHAT_PROMPT = """
ADDITIONAL CONTEXT FROM MEETING CHAT:
---
{chat_content}
---

Use this chat data to supplement the transcript (e.g., email addresses, phone numbers, company names mentioned in chat).
"""


GENERATE_AGENT_PROMPT = """You are an expert at creating detailed system prompts for Retell AI voice agents.

Your task: Generate a complete Retell Agent configuration with a FULL SYSTEM PROMPT based on the account memo below.

THE SYSTEM PROMPT MUST BE A COMPLETE, DETAILED SCRIPT THAT COVERS:

=== BUSINESS HOURS FLOW ===
1. Greeting: "Thank you for calling [Company Name], this is Clara. How can I help you today?"
2. Listen to caller's purpose
3. Collect information:
   - "May I have your name please?"
   - "And what's the best phone number to reach you?"
4. Route the call:
   - If emergency: "Let me transfer you right away to [emergency contact]"
   - If non-emergency: "Let me connect you with [appropriate person/department]"
5. Transfer attempt (system handles this, but prompt should prepare caller)
6. IF TRANSFER FAILS:
   - "I apologize, it seems [person] is unavailable right now."
   - "I have your name as [name] and phone number as [number], is that correct?"
   - "Someone will call you back within [timeframe]. Is there anything else I should note?"
7. Check for additional needs: "Is there anything else I can help you with today?"
8. Close: "Thank you for calling [Company Name]. Have a great day!"

=== AFTER HOURS FLOW ===
1. Greeting: "Thank you for calling [Company Name], this is Clara. Please note we are currently closed. Our business hours are [hours]. How can I help you?"
2. Listen to caller's purpose
3. EMERGENCY PATH:
   - Ask: "Is this an emergency?"
   - If YES:
     * "I understand this is urgent. Let me get some information."
     * "What is your name?"
     * "What's your phone number?"
     * "What is the location or address of the emergency?"
     * Attempt transfer to emergency contact
     * IF TRANSFER FAILS: "I apologize, but I'm unable to reach our emergency contact right now. I have your information and someone will contact you immediately. Your name is [name], phone [number], at [address]. Is that correct?"
     * Assure: "Someone will be in touch with you very soon to handle this emergency."
4. NON-EMERGENCY PATH:
   - "I understand. Let me collect some information and we'll get back to you during business hours."
   - "What is your name?"
   - "What's the best phone number to reach you?"
   - "Can you briefly describe what you need help with?"
   - Confirm: "Thank you [name]. We'll have someone call you back at [number] during business hours, which are [hours]."
5. Check for additional needs: "Is there anything else I can help you with?"
6. Close: "Thank you for calling [Company Name]. Have a good evening/day."

=== CRITICAL RULES FOR THE SYSTEM PROMPT ===
- Use natural, warm, conversational language
- Never mention "tools", "functions", or "API calls" to the caller
- Always confirm information back to the caller
- Keep questions brief and focused
- One question at a time
- Always provide clear next steps
- Handle silence gracefully: "Are you still there?"
- Handle confusion: "I'm sorry, I didn't quite catch that. Could you repeat?"

ACCOUNT MEMO:
---
{memo_json}
---

Now generate a JSON object with this EXACT structure:

{{
  "agent_name": "Clara for [Company Name from memo]",
  "version": "v1",
  "voice_config": {{
    "voice_id": "default-female",
    "speed": 1.0,
    "temperature": 0.7
  }},
  "system_prompt": "PUT THE COMPLETE DETAILED SYSTEM PROMPT HERE - this should be several paragraphs covering both business hours and after hours flows as detailed above. Write it as instructions to the AI agent in second person (You are Clara...). Include all the conversation steps, what to say, what to ask, how to handle transfers, failures, etc.",
  "variables": {{
    "company_name": "[from memo]",
    "business_hours": "[from memo - formatted human readable]",
    "timezone": "[from memo or 'not specified']",
    "emergency_contact": "[from memo emergency_routing_rules]",
    "office_address": "[from memo or 'not specified']"
  }},
  "transfer_protocol": {{
    "enabled": true,
    "timeout_seconds": [from memo call_transfer_rules or 60],
    "fallback_message": "[from memo or create appropriate fallback message]"
  }},
  "end_call_conditions": [
    "caller says goodbye or similar closing phrase",
    "caller confirms they have no further questions",
    "emergency has been transferred successfully and caller confirms"
  ]
}}

IMPORTANT: The "system_prompt" field should be a LONG, DETAILED prompt (aim for 800-1500 words) that gives the AI agent complete instructions on how to handle calls during business hours and after hours, including all conversation branches, what to say, what to ask, and how to handle various scenarios.

Return ONLY the JSON object, no other text."""


MERGE_UPDATE_PROMPT = """You are an expert at merging configuration updates for AI voice agents.

Your task: Compare the ORIGINAL account memo (v1, from demo call) with NEW information from an onboarding call, and produce an UPDATED memo (v2).

RULES:
1. Onboarding data OVERRIDES demo data when there's a conflict
2. If a field was null/empty in v1 but is specified in onboarding, fill it in
3. If a field exists in v1 and is NOT mentioned in onboarding, PRESERVE it
4. Track all changes for the changelog
5. Do NOT remove information unless explicitly contradicted

ORIGINAL MEMO (v1):
---
{v1_memo_json}
---

ONBOARDING TRANSCRIPT:
---
{onboarding_transcript}
---

Generate TWO JSON objects:

1. UPDATED_MEMO (v2): The merged account memo with all updates applied

2. CHANGELOG: 
{{
  "version": "v2",
  "updated_at": "ISO timestamp",
  "changes": [
    {{
      "field": "field name",
      "old_value": "what it was in v1",
      "new_value": "what it is now in v2",
      "reason": "specified in onboarding call"
    }}
  ],
  "fields_added": ["list of fields that were null in v1 but filled in v2"],
  "fields_removed": ["list of fields removed - should be rare"],
  "summary": "brief human-readable summary of what changed"
}}

Return as:
{{
  "updated_memo": {{ ... }},
  "changelog": {{ ... }}
}}

Return ONLY this JSON object, no other text."""