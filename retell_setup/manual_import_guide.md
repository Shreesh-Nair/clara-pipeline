# Retell Manual Import Guide

Since Retell requires a paid plan for API access, this guide shows how to manually configure the agent using the generated spec.

---

## Step 1: Create Retell Account

1. Go to https://www.retellai.com/
2. Sign up for account (free trial available)
3. Verify email
4. Log in to dashboard

---

## Step 2: Create New Agent

1. In Retell dashboard, click **"Agents"** → **"Create Agent"**
2. **Agent Name:** `Clara for [Company Name]`
   - Example: `Clara for Ben's Electric Solutions`
3. **Voice Selection:** Choose a voice (e.g., "Joanna - Female, Professional")
4. Click **"Create"**

---

## Step 3: Import System Prompt

1. **Open the generated agent spec:**
   - Navigate to: `outputs/accounts/[account_id]/v2/agent_spec.json`
   - Example: `outputs/accounts/bens_electric_solutions/v2/agent_spec.json`

2. **Copy the `system_prompt` field:**
   - Open the JSON file in a text editor
   - Find the `"system_prompt"` field
   - Copy the entire prompt text (should be 800-1500 words)

3. **In Retell agent settings:**
   - Find the **"System Prompt"** or **"Agent Instructions"** text area
   - Paste the copied prompt
   - Review to ensure formatting is clean (no extra quotes or escape characters)

---

## Step 4: Configure Variables

From the agent spec JSON, configure these in Retell:

### Required Variables

1. **Company Name**
   - Source: `variables.company_name` in agent spec
   - Example: `Ben's Electric Solutions`

2. **Business Hours**
   - Source: `variables.business_hours` in agent spec
   - Example: `Monday-Friday, 8:30 AM - 5:00 PM`

3. **Timezone**
   - Source: `variables.timezone` in agent spec
   - Example: `America/Denver` or `not specified`

4. **Emergency Contact**
   - Source: `variables.emergency_contact` in agent spec
   - Example: Phone number or department name

5. **Office Address** (if available)
   - Source: `variables.office_address` in agent spec

### How to Add Variables in Retell

If Retell supports dynamic variables:
- Add them as placeholders in the system prompt
- Configure values in Retell's variable settings

If not:
- Replace placeholders in the system prompt with actual values before pasting

---

## Step 5: Configure Transfer Settings

From `transfer_protocol` in agent spec:

1. **Enable Call Transfer:** `transfer_protocol.enabled` (should be `true`)

2. **Transfer Timeout:**
   - Source: `transfer_protocol.timeout_seconds`
   - Example: 60 seconds
   - Set in Retell's transfer settings

3. **Fallback Behavior:**
   - Source: `transfer_protocol.fallback_message`
   - Example: "I apologize, it seems they're unavailable right now..."
   - Configure what happens if transfer fails

4. **Transfer Numbers:**
   - Get from `emergency_routing_rules.transfer_to` in the memo
   - Add to Retell's transfer destinations

---

## Step 6: Configure End Call Conditions

From `end_call_conditions` in agent spec:

Retell should end the call when:
- Caller says "goodbye" or similar closing phrase
- Caller confirms they have no further questions
- Emergency has been transferred successfully and caller confirms

Add these as end-call triggers in Retell settings (if supported).

---

## Step 7: Test the Agent

1. In Retell dashboard, click **"Test Call"** or use the test phone number

2. **Test Scenarios:**

   **Scenario A: Business Hours Non-Emergency**
   - Call during business hours
   - Ask for a service (e.g., "I need an electrician")
   - Provide name and phone number
   - Verify Clara attempts transfer or collects info properly

   **Scenario B: After Hours Emergency**
   - Call after hours
   - State it's an emergency
   - Verify Clara:
     - Immediately asks for name, phone, address
     - Attempts transfer to emergency contact
     - Handles transfer failure gracefully

   **Scenario C: After Hours Non-Emergency**
   - Call after hours
   - Request non-emergency service
   - Verify Clara:
     - Collects name, phone, description
     - Promises callback during business hours
     - Asks "anything else?"

3. **Verify Clara:**
   - Follows the conversation flow correctly
   - Collects required information
   - Handles transfer failures gracefully
   - Never mentions "function calls" or "tools"
   - Asks "Is there anything else I can help you with?"
   - Closes professionally

---

## Step 8: Update from v1 to v2 (After Onboarding)

When onboarding is complete and you have v2:

1. **Review Changelog:**
   - Open `outputs/accounts/[account_id]/changes.json`
   - See exactly what changed from v1 → v2
   - Verify all changes are correct

2. **Update Agent in Retell:**
   - Open `outputs/accounts/[account_id]/v2/agent_spec.json`
   - Copy the updated `system_prompt`
   - In Retell, edit the existing agent
   - Replace system prompt with v2 version
   - Update any changed variables
   - Save

3. **Re-test:**
   - Run test scenarios again
   - Verify new information is reflected
   - Check that unchanged functionality still works

---

## Troubleshooting

### System Prompt Too Long
- Retell may have character limits
- If so, condense the prompt while preserving key flows
- Focus on critical paths: emergency vs non-emergency

### Transfer Not Working
- Verify phone numbers are in correct format
- Check Retell's transfer settings/permissions
- Test with a real phone number you control

### Agent Doesn't Follow Flow
- Review system prompt for clarity
- Ensure instructions are explicit
- Add more specific examples if needed

### Variables Not Populating
- Check if Retell supports dynamic variables
- If not, hardcode values in the prompt

---

## Alternative: API Integration (Paid Plan Required)

If you upgrade to Retell's paid plan with API access:

1. **Get API Key:**
   - Go to Retell dashboard → Settings → API Keys
   - Copy your API key

2. **Update `.env`:**
RETELL_API_KEY=your_retell_api_key_here

text


3. **Future Enhancement:**
- Create `scripts/retell_sync.py`
- Automatically create/update agents via Retell API
- No manual copy/paste needed

---

## Appendix: Field Mapping Reference

| Generated Field | Retell Setting | Location in Spec |
|---|---|---|
| `agent_name` | Agent Name | Top level |
| `voice_config.voice_id` | Voice Selection | voice_config object |
| `voice_config.speed` | Speaking Speed | voice_config object |
| `system_prompt` | System Prompt / Instructions | Top level (main field) |
| `variables.company_name` | Variable or hardcode | variables object |
| `variables.business_hours` | Variable or hardcode | variables object |
| `variables.timezone` | Variable or hardcode | variables object |
| `variables.emergency_contact` | Transfer destination | variables object |
| `transfer_protocol.enabled` | Enable Call Transfer | transfer_protocol object |
| `transfer_protocol.timeout_seconds` | Transfer Timeout | transfer_protocol object |
| `transfer_protocol.fallback_message` | Fallback Message | transfer_protocol object |
| `end_call_conditions` | End Call Triggers | Array at top level |

---

## Example: What to Copy

**From `agent_spec.json`:**

```json
{
"system_prompt": "You are Clara, the AI voice agent for Ben's Electric Solutions. Your primary goal is to provide excellent customer service...",
...
}
