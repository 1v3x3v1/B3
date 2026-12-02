import json, subprocess, sys

METRICS_FILE = "mock_metrics.json"

def investigate_with_autosre(alert_text, service):
    try:
        result = subprocess.run(
            ["autosre", "investigate", alert_text, "--service", service],
            capture_output=True, text=True, timeout=120
        )
        return result.stdout + result.stderr
    except FileNotFoundError:
        return None
    except Exception as e:
        return f"[autosre error] {e}"

def investigate_fallback(service):
    with open(METRICS_FILE) as f:
        data = json.load(f)
    svc = data.get(service, {})
    error_rate = svc.get("error_rate", 0)
    latency = svc.get("latency_p99_ms", 0)

    if error_rate > 0.05:
        return {
            "service": service,
            "root_cause": f"{service} error rate {error_rate:.1%} (threshold 5%)",
            "incident_type": "high_error_rate",
            "confidence": 0.85,
        }
    if latency > 1000:
        return {
            "service": service,
            "root_cause": f"{service} p99 latency {latency}ms (threshold 1000ms)",
            "incident_type": "high_latency",
            "confidence": 0.85,
        }
    return None

if __name__ == "__main__":
    service = sys.argv[1] if len(sys.argv) > 1 else "checkout-service"
    alert = f"{service} 500 errors"
    out = investigate_with_autosre(alert, service)
    if out:
        print(out)
    else:
        result = investigate_fallback(service)
        print(json.dumps(result, indent=2))
