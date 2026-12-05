# B3: AI On-Call Engineer

An AI agent that monitors a live Python application. When the app crashes, the agent reads the real error logs, asks an LLM (Groq) for the root cause, automatically restores the previous working code, and verifies the system is back online.

## Architecture
1. **Target App (`target_app/`):** A Flask API with `/api/health` and `/api/data`. It logs crashes to `app_errors.log`.
2. **The Agent (`agent.py`):** Monitors the health endpoint. On failure, it reads the logs, calls the LLM, checks out the previous working commit, and verifies.
3. **The Breaker (`breaker.py`):** Simulates a bad deployment by changing the DB connection string and committing it.

## Setup & Run

You need **3 terminal windows**.

### Terminal 1: Start the App
```bash
cd target_app
pip install flask
python3 app.py
