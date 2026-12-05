# B3: AI On-Call Engineer

An autonomous agent that monitors a Python application. When the app crashes, the agent captures the logs, uses an LLM (Groq) to find the root cause, restores the code from Git, restarts the process, and verifies the fix.

## Setup

```bash
pip install -r requirements.txt
export GROQ_API_KEY="gsk_your_api_key_here" # Optional, falls back to rule-based diagnosis
cat > .github/workflows/test.yml << 'EOF'
name: B3 Closed-Loop Test

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
    - uses: actions/checkout@v3
    - name: Set up Python
      uses: actions/setup-python@v4
      with:
        python-version: '3.10'
    - name: Install dependencies
      run: |
        python -m pip install --upgrade pip
        pip install -r requirements.txt
        pip install pytest
    - name: Run E2E Test
      run: |
        python3 test_closed_loop.py
