import subprocess
import time
import requests
import hashlib
from agent import APP_URL, get_evidence, remediate, verify, write_report, TARGET_DIR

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
    APP_PROCESS = subprocess.Popen(["python3", "app.py"], cwd=TARGET_DIR)
    time.sleep(2)

def get_file_hash():
    path = f"{TARGET_DIR}/app.py"
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()

def test_closed_loop():
    # 1. Capture original git state to restore later
    original_head = subprocess.run(["git", "-C", TARGET_DIR, "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    original_hash = get_file_hash()

    try:
        start_app()
        health = requests.get(f"{APP_URL}/api/health", timeout=3)
        assert health.status_code == 200

        # Break the app
        subprocess.run(["python3", "breaker.py"], check=True)
        start_app()
        
        health = requests.get(f"{APP_URL}/api/health", timeout=3)
        assert health.status_code == 500

        # Run the agent logic
        logs, diff, commit = get_evidence()
        assert commit
        
        remediation_succeeded, remediation_status = remediate(commit)
        assert remediation_succeeded, remediation_status
        
        verified = verify(pass_count=3, timeout=3, delay=1)
        assert verified

        # Verify the file is actually back to the baseline
        assert get_file_hash() == original_hash, "File hash did not return to original state!"

        write_report(
            {"source": "e2e-test", "confidence": "high", "root_cause": "Bad database configuration", "evidence": "Health endpoint returned 500."},
            "LLM not used.", remediation_status, logs, verified
        )
        print("E2E closed-loop test passed.")
        
    finally:
        terminate_app()
        # 2. CLEANUP: Force restore to original commit and clean working tree
        subprocess.run(["git", "-C", TARGET_DIR, "reset", "--hard", original_head], check=True)
        print("Git state cleaned up.")

if __name__ == "__main__":
    test_closed_loop()
