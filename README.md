# B3: Autonomous AI On-Call Engineer

B3 is an autonomous AI agent that monitors software running in production. When the software breaks (returning 500 errors), B3 acts as an on-call engineer: it reads the logs, checks the recent code changes, uses an LLM to find the root cause, rolls back the bad code, and verifies the fix.

## Architecture
1. **Target App:** A simple Flask app simulating a production service.
2. **Breaker:** A script that pushes a "bad deployment" (modifies the code), causing the app to crash.
3. **Agent:** A Python script that monitors the app, extracts the `git diff` and error logs, sends them to Groq (LLM) for root cause analysis, and executes a `git rollback` to fix the issue.
4. **Dashboard:** A Tkinter GUI showing the live incident response and AI reasoning.

## AI Tools & Libraries Used
*   **Groq API (Llama-3.1-8b-instant):** For fast, real-time root cause analysis of the logs and code diffs.
*   **Python 3:** Core logic.
*   **Flask:** The target web application.
*   **Requests:** For health-check pings.
*   **Tkinter:** For the GUI dashboard.

## How to Install and Run

**1. Set your API Key:**
```bash
export GROQ_API_KEY="gsk_your_key_here"
