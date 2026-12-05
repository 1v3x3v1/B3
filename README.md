# B3: AI On-Call Engineer

**Problem Statement:** B3.The AI on-call engineer

## How it Works
1. **Target App (`target_app/`):** A Flask API with a `/api/health` endpoint that checks DB connectivity.
2. **The Breaker (`breaker.py`):** Simulates a bad deployment by changing the DB string and committing it.
3. **The Agent (`agent.py`):** Monitors `/api/health`. When it detects a 500 error, it gathers the `git diff`, asks the LLM (Groq) for the root cause, checks out the previous working commit, and verifies the fix.

## Run the Demo

**Terminal 1: Start the App**
```bash
cd target_app
python3 app.py
