# B3: Autonomous AI On-Call Engineer

B3 demonstrates a closed-loop incident-response workflow:
1. A Flask target app exposes `/api/health` and `/api/data`.
2. `breaker.py` introduces a database configuration failure.
3. `agent.py` collects logs and Git changes.
4. The agent restores `app.py` from `known-good`.
5. The agent restarts Flask and verifies both endpoints.

## Install
```bash
python3 -m pip install -r requirements.txt
git -C target_app tag -f known-good HEAD
