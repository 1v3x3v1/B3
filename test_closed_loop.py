import subprocess
import time
import tempfile
import shutil
import requests
import hashlib
from pathlib import Path
import agent

APP_PROCESS = None

def terminate_app():
    global APP_PROCESS
    if APP_PROCESS:
        APP_PROCESS.terminate()
        try: APP_PROCESS.wait(timeout=5)
        except subprocess.TimeoutExpired: APP_PROCESS.kill()
        APP_PROCESS = None

def start_app(target_dir):
    global APP_PROCESS
    terminate_app()
    APP_PROCESS = subprocess.Popen(
        ["python3", "app.py"], cwd=target_dir,
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
    )
    time.sleep(2)

def run_git(repo, *args):
    return subprocess.run(
        ["git", "-C", str(repo), *args],
        capture_output=True, text=True, check=False
    )

def get_hash(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()

def test_closed_loop():
    root = Path(__file__).resolve().parent
    src_repo = root / "target_app"

    with tempfile.TemporaryDirectory() as workdir:
        test_repo = Path(workdir) / "target_app"
        shutil.copytree(src_repo, test_repo, ignore=shutil.ignore_patterns("__pycache__", "app_errors.log"))

        baseline = run_git(test_repo, "rev-parse", "HEAD")
        if baseline.returncode != 0:
            raise RuntimeError("Test baseline missing.")
        
        orig_hash = get_hash(test_repo / "app.py")

        # Inject test paths into agent module
        agent.TARGET_DIR = str(test_repo)
        agent.APP_URL = "http://localhost:5000"

        start_app(test_repo)

        h = requests.get(f"{agent.APP_URL}/api/health", timeout=3)
        d = requests.get(f"{agent.APP_URL}/api/data", timeout=3)
        assert h.status_code == 200
        assert d.status_code == 200

        breaker_code = (root / "breaker.py").read_text()
        test_breaker = test_repo.parent / "breaker.py"
        test_breaker.write_text(breaker_code)
        
        subprocess.run(["python3", str(test_breaker)], cwd=test_repo.parent, check=True)
        start_app(test_repo)

        h = requests.get(f"{agent.APP_URL}/api/health", timeout=3)
        d = requests.get(f"{agent.APP_URL}/api/data", timeout=3)
        assert h.status_code == 500
        assert d.status_code == 500

        logs, diff, bad_commit = agent.get_evidence(0)
        assert bad_commit

        success, rem_status = agent.remediate(baseline.stdout.strip())
        assert success, rem_status
        
        verified = agent.verify(pass_count=3, timeout=3, delay=1)
        assert verified
        assert get_hash(test_repo / "app.py") == orig_hash

        agent.write_report(
            {"source": "e2e-test", "confidence": "high", "root_cause": "Bad DB", "evidence": "HTTP 500."},
            "LLM not used.", rem_status, logs, verified
        )
        print("E2E Test Passed.")

if __name__ == "__main__":
    try:
        test_closed_loop()
    finally:
        terminate_app()
