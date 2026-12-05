import subprocess
import time
import requests
from agent import APP_URL, get_evidence, remediate, verify, write_report

APP_PROCESS = None

def terminate_app():
    global APP_PROCESS
    if APP_PROCESS is not None:
        APP_PROCESS.terminate()
        APP_PROCESS.wait(timeout=5)
        APP_PROCESS = None

def start_app():
    global APP_PROCESS
    terminate_app()
    APP_PROCESS = subprocess.Popen(["python3", "app.py"], cwd="target_app")
    time.sleep(2)

def test_closed_loop():
    start_app()

    health = requests.get(f"{APP_URL}/api/health", timeout=3)
    data = requests.get(f"{APP_URL}/api/data", timeout=3)
    assert health.status_code == 200
    assert data.status_code == 200

    subprocess.run(["python3", "breaker.py"], check=True)
    start_app()

    health = requests.get(f"{APP_URL}/api/health", timeout=3)
    data = requests.get(f"{APP_URL}/api/data", timeout=3)
    assert health.status_code == 500
    assert data.status_code == 500

    logs, diff, commit = get_evidence()
    assert commit

    remediation_succeeded, remediation_status = remediate(commit)
    assert remediation_succeeded, remediation_status

    verified = verify(pass_count=3, timeout=3, delay=1)
    assert verified

    write_report(
        {"source": "e2e-test", "confidence": "high", "root_cause": "Bad database configuration", "evidence": "Health and data endpoints returned HTTP 500."},
        "LLM not used.", remediation_status, logs, verified
    )

    terminate_app()
    print("E2E closed-loop test passed.")

if __name__ == "__main__":
    try:
        test_closed_loop()
    finally:
        terminate_app()
