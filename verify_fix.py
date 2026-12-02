import json, time, sys

METRICS_FILE = "mock_metrics.json"

def verify_recovery(service, metric, threshold, max_wait=60):
    start = time.time()
    while time.time() - start < max_wait:
        with open(METRICS_FILE) as f:
            data = json.load(f)
        current = data.get(service, {}).get(metric, 999)
        print(f"[verifier] {service}.{metric} = {current} (threshold: {threshold})")
        if current <= threshold:
            print("[verifier] RECOVERY CONFIRMED")
            return True
        time.sleep(5)
    print("[verifier] TIMEOUT - recovery NOT confirmed")
    return False

if __name__ == "__main__":
    ok = verify_recovery("checkout-service", "error_rate", 0.01)
    sys.exit(0 if ok else 1)
