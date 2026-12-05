# B3: AI On-Call Engineer

An autonomous agent that monitors a Python application. When the app crashes, the agent captures the logs, uses an LLM (Groq) to find the root cause, restores the code from Git, restarts the process, and verifies the fix.

## Setup

```bash
pip install -r requirements.txt
export GROQ_API_KEY="gsk_your_api_key_here" # Optional, falls back to rule-based diagnosis
