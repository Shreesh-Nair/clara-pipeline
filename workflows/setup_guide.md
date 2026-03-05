# n8n Workflow Setup Guide

> **⚠️ Note for Windows Users**: If `npm install n8n -g` encounters network timeout issues, use **Option 1 (n8n Cloud)** instead. The Python pipeline works standalone without n8n.

---

## Option 1: n8n Cloud (Easiest - Recommended)

1. Go to https://n8n.io/
2. Click "Start for Free"
3. Create account (free tier, no credit card needed)
4. Import workflow:
   - Click "Workflows" → "Add workflow" → "Import from File"
   - Select `workflows/n8n_workflow.json`
5. Configure nodes:
   - Click "Set Pipeline Variables" node
   - Update paths to match your project location
6. Click "Execute Workflow" button (top right)

---

## Option 2: n8n Local Installation (npm)

### Prerequisites
- Node.js 18+ installed
- npm installed

### Installation Steps

```bash
# Install n8n globally
npm install n8n -g

# Start n8n
n8n start