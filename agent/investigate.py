import json
import subprocess
import sys
from datetime import datetime

from agent.anomaly import detector
from agent.config_integrity import check_config
from alerts.mailer import send_alert

METRICS_FILE = "mock_metrics.json"
CONFIG_PATH = "service_config.json"


def investigate_with_autosre(alert_text, service):
    try:
        result = subprocess.run(
            ["autosre", "investigate", alert_text, "--service", service],
            capture_output=True, text=True, timeout=30,
        )
        out = (result.stdout or "") + (result.stderr or "")
        bad = ("No such command", "Usage:", "Error:", "Traceback")
        if result.returncode != 0 or any(b in out for b in bad):
            return None
        return out
    except FileNotFoundError:
        return None
    except Exception:
        return None


def _read_metrics(service):
    with open(METRICS_FILE) as f:
        return json.load(f).get(service, {})


def _behavior_event(service, metrics):
    hour = datetime.now().hour
    gap = 1.0
    size_change = 0
    write_count = 1
    return [hour, gap, size_change, write_count]


def investigate_fallback(service):
    metrics = _read_metrics(service)

    tamper = check_config(CONFIG_PATH)
    if tamper:
        result = {
            "service": service,
            "root_cause": f"config hash mismatch on {tamper['path']} "
                          f"(expected {tamper['expected']}, found {tamper['found']})",
            "incident_type": "config_tampered",
            "confidence": 0.95,
        }
        send_alert("CONFIG TAMPERED", service,
                   [("Path", tamper["path"]),
                    ("Expected", tamper["expected"]),
                    ("Found", tamper["found"])],
                   level="ERROR")
        return result

    error_rate = metrics.get("error_rate", 0)
    latency = metrics.get("latency_p99_ms", 0)

    if error_rate > 0.05:
        result = {
            "service": service,
            "root_cause": f"{service} error rate {error_rate:.1%} (threshold 5%)",
            "incident_type": "high_error_rate",
            "confidence": 0.85,
        }
        send_alert("HIGH ERROR RATE", service,
                   [("Error rate", f"{error_rate:.1%}"),
                    ("Threshold", "5%")])
        return result

    if latency > 1000:
        result = {
            "service": service,
            "root_cause": f"{service} p99 latency {latency}ms (threshold 1000ms)",
            "incident_type": "high_latency",
            "confidence": 0.85,
        }
        send_alert("HIGH LATENCY", service,
                   [("p99 latency", f"{latency}ms"),
                    ("Threshold", "1000ms")])
        return result

    event = _behavior_event(service, metrics)
    detector.record(service, event)
    anomaly = detector.flag(service, event)
    if anomaly:
        result = {
            "service": service,
            "root_cause": f"behavioral anomaly (score {anomaly['score']})",
            "incident_type": "behavioral_anomaly",
            "confidence": 0.7,
        }
        send_alert("BEHAVIORAL ANOMALY", service,
                   [("Score", anomaly["score"]),
                    ("Event", anomaly["event"])])
        return result

    return None


if __name__ == "__main__":
    service = sys.argv[1] if len(sys.argv) > 1 else "checkout-service"
    alert = f"{service} 500 errors"
    out = investigate_with_autosre(alert, service)
    if out:
        print(out)
    else:
        result = investigate_fallback(service)
        print(json.dumps(result, indent=2) if result else "No incident detected.")
