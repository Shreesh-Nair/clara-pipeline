Simple README.md - Copy This Exactly
Save as clara-pipeline/README.md:

Markdown

# Clara Pipeline - AI Voice Agent Automation

**Author:** Shreesh R Nair  
**Registration:** 22BAI1120  
**Date:** March 2026
**Video Link: https://www.loom.com/share/a193794384b24225a71d15ab8d64c7c7
---

## Overview

Automates converting call recordings into AI voice agent configurations for Retell.

**Demo Call → v1 Agent Spec → Onboarding Call → v2 Agent Spec + Changelog**

Zero-cost using Groq free tier.

---

## Features

- Demo call processing (audio → structured memo → agent spec)
- Onboarding call processing (updates v1 → v2 with changelog)
- No hallucination (flags missing data)
- Batch processing
- Visual diff viewer
- Zero cost (Groq free tier)

---

## Quick Start

### Install

```bash
pip install -r requirements.txt
echo "GROQ_API_KEY=your_key_here" > .env
Get key: https://console.groq.com/

Run Demo Pipeline
Bash

python scripts/pipeline.py demo --input data/demo/case_01
Output: outputs/accounts/bens_electric_solutions/v1/

Run Onboarding Pipeline
Bash

python scripts/pipeline.py onboarding --input data/onboarding/case_01 --account bens_electric_solutions
Output: outputs/accounts/bens_electric_solutions/v2/ + changes.json

View Diff
Bash

python scripts/diff_viewer.py
Open outputs/accounts/diff.html

Project Structure
text

clara-pipeline/
├── scripts/          # Python modules
├── workflows/        # n8n workflow + architecture
├── data/             # Input recordings/transcripts
├── outputs/          # Generated memos + agent specs
├── logs/             # Execution logs
├── retell_setup/     # Retell import guide
└── tasks.json        # Task tracker
How It Works
Pipeline A: Demo → v1

Transcribe audio (Groq Whisper)
Extract business info (Groq LLM)
Generate agent spec v1 (Groq LLM)
Save to outputs/v1/
Pipeline B: Onboarding → v2

Load v1 memo
Transcribe onboarding call
Merge updates (Groq LLM)
Generate agent spec v2
Create changelog
Save to outputs/v2/
Output Files
Account Memo (memo.json)

14 fields: company name, business hours, services, emergency rules, etc.
questions_or_unknowns: flags missing data (no hallucination)
Agent Spec (agent_spec.json)

Complete Retell configuration
System prompt with business hours + after hours flows
Transfer protocol + variables
Changelog (changes.json)

Shows what changed v1 → v2
Old value → new value + reason
Tech Stack
Python 3.7+
Groq API (Whisper + Llama 3.3) - Free tier
Local JSON storage
n8n workflow (optional)
Total cost: $0

n8n Workflow
Workflow JSON: workflows/n8n_workflow.json

Import to n8n Cloud:

Go to https://n8n.io/
Create free account
Import workflow JSON
Note: n8n Cloud cannot execute local scripts. Use Python CLI for actual execution.

Retell Integration
Generate agent spec → Import manually to Retell

Guide: retell_setup/manual_import_guide.md

Steps:

Open outputs/accounts/[id]/v2/agent_spec.json
Copy system_prompt field
Paste into Retell dashboard
Configure variables
Test
Troubleshooting
"GROQ_API_KEY not found"

Create .env file with your key
"Transcript too long"

Normal, auto-chunks for free tier
"v1 memo not found"

Run demo pipeline first
Groq rate limit

Auto-retries, wait a minute if persistent
