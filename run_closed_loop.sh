#!/bin/bash
set -e

echo "=== 1. Inject fault ==="
python3 inject_fault.py

echo ""
echo "=== 2. Agent investigates ==="
python3 -m agent.investigate checkout-service

echo ""
echo "=== 2.5 Remediation (simulated rollback) ==="
python3 - <<'PYEOF'
import json
with open("mock_metrics.json") as f:
    d = json.load(f)
d["checkout-service"]["error_rate"] = 0.002
d["checkout-service"]["latency_p99_ms"] = 120
with open("mock_metrics.json", "w") as f:
    json.dump(d, f, indent=2)
print("[remediation] checkout-service rolled back to healthy")
PYEOF

echo ""
echo "=== 3. Independent verification (separate process) ==="
python3 verify_fix.py
RESULT=$?

if [ $RESULT -eq 0 ]; then
    echo ""
    echo "CLOSED LOOP SUCCESS"
else
    echo ""
    echo "VERIFICATION FAILED - escalate to human"
fi
