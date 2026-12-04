# B3: Autonomous AI On-Call Engineer

B3 is a simulated autonomous operations workflow that detects service incidents, investigates them, sends alerts, and verifies recovery. It demonstrates a closed-loop incident-response pipeline using mock service metrics and configuration checks rather than monitoring a live production application.

## How It Works

The `run_closed_loop.sh` script runs these stages:

1. **Inject a fault**: `inject_fault.py` changes the `checkout-service` metrics in `mock_metrics.json`, setting the error rate to 12% and p99 latency to 2400 ms.
2. **Investigate**: `agent/investigate.py` first tries the `autosre` CLI. If it is unavailable or returns an error, B3 uses built-in fallback checks for configuration tampering, high error rates, high latency, and behavioral anomalies.
3. **Remediate**: The script simulates rollback by restoring healthy metrics for `checkout-service`.
4. **Verify**: `verify_fix.py` independently checks `mock_metrics.json` until the error rate is at or below 1%, or until the timeout expires.

## Repository Layout

- `agent/` - incident investigation, anomaly detection, and configuration-integrity logic
- `alerts/` - alert delivery implementation
- `dashboard/` - dashboard-related files
- `eval/` - evaluation and test data
- `inject_fault.py` - creates a simulated fault
- `inject_tamper.py` - creates a simulated configuration-tampering incident
- `verify_fix.py` - verifies service recovery
- `run_closed_loop.sh` - runs the complete closed-loop demo
- `mock_metrics.json` - mock metrics used by the workflow
- `service_config.json` - service configuration used by integrity checks
- `config_baseline.json` - baseline configuration hashes

## Requirements

- Python 3
- The dependencies listed in `requirements.txt`
- Bash

Install the Python dependencies:

```bash
python3 -m pip install -r requirements.txt
```

## Run the Closed-Loop Demo

From the repository root:

```bash
bash run_closed_loop.sh
```

The script prints each stage, the fallback investigation result, and a final `CLOSED LOOP SUCCESS` or `VERIFICATION FAILED` status.

You can also run the investigator directly:

```bash
python3 -m agent.investigate checkout-service
```

This uses `autosre investigate` when available and falls back to the built-in checks otherwise.

## Verification

Run the independent recovery check directly:

```bash
python3 verify_fix.py
```

It succeeds when `checkout-service.error_rate` is `0.01` or lower.
