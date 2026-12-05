# B3: Autonomous AI On-Call Engineer

B3 is a simulated AI on-call engineer that detects an application failure, gathers evidence, identifies the likely root cause, restores the last known-good code, restarts the app, and verifies recovery.

## What the Demo Shows

1. A Flask application exposes `/api/health` and `/api/data`.
2. `breaker.py` creates a bad deployment by changing the database configuration.
3. `agent.py` detects the outage and collects application logs plus the Git diff.
4. An optional Groq model analyzes the evidence.
5. B3 restores `target_app/app.py` from the `known-good` Git tag.
6. The agent restarts Flask and verifies both endpoints before producing an incident report.

## Requirements

- Python 3.10+
- Git
- A local terminal with three terminal windows

## Setup

From the repository root:

```bash
python3 -m pip install -r requirements.txt
```

Create the known-good baseline before starting the demo:

```bash
git -C target_app tag -f known-good HEAD
```

The Groq API key is optional. Without it, B3 uses deterministic fallback analysis:

```bash
export GROQ_API_KEY="gsk_your_api_key_here"
export GROQ_MODEL="llama-3.3-70b-versatile"
```

## Run the Live Demo

### Terminal 1: Start the target app

```bash
python3 target_app/app.py
```

Healthy endpoints:

- `http://127.0.0.1:5000/api/health`
- `http://127.0.0.1:5000/api/data`

### Terminal 2: Start B3

```bash
python3 agent.py
```

B3 monitors `/api/health` and prints alerts, evidence collection, analysis, remediation, and verification status.

### Terminal 3: Inject the failure

```bash
python3 breaker.py
```

The breaker changes `target_app/app.py`, creates a Git commit, and leaves the running Flask process with the bad configuration until B3 restarts it.

Once B3 completes remediation, verify it in the browser or terminal:

```bash
curl http://127.0.0.1:5000/api/health
curl http://127.0.0.1:5000/api/data
```

B3 writes the result to `incident_report.md`.

## Run the Automated Test

The end-to-end test uses a temporary copy and does not modify the repository’s original target app:

```bash
python3 test_closed_loop.py
```

Expected output ends with:

```text
E2E closed-loop test passed.
```

## Project Files

- `target_app/app.py` - Demo Flask application.
- `breaker.py` - Simulates a bad deployment.
- `agent.py` - Monitors, diagnoses, remediates, and verifies.
- `test_closed_loop.py` - Automated end-to-end demo test.
- `.github/workflows/test.yml` - Runs the test on pushes and pull requests.
- `incident_report.md` - Generated after an incident.

## Reset for Another Demo

To remove the bad deployment manually:

```bash
git -C target_app reset --hard known-good
```

Then restart `target_app/app.py`.
