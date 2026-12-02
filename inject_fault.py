import json

METRICS_FILE = "mock_metrics.json"

def inject():
    with open(METRICS_FILE) as f:
        data = json.load(f)
    data["checkout-service"]["error_rate"] = 0.12
    data["checkout-service"]["latency_p99_ms"] = 2400
    with open(METRICS_FILE, "w") as f:
        json.dump(data, f, indent=2)
    print("[inject] checkout-service error_rate -> 0.12 (12%)")

if __name__ == "__main__":
    inject()
