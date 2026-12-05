import shutil
import subprocess
import tempfile
import time
from pathlib import Path
import requests
import agent

ROOT = Path(__file__).resolve().parent
SOURCE_TARGET = ROOT / "target_app"
APP_PROCESS = None

def terminate_app():
    global APP_PROCESS
    if APP_PROCESS is not None:
        APP_PROCESS.terminate()
        try: APP_PROCESS.wait(timeout=5)
        except subprocess.TimeoutExpired: APP_PROCESS.kill()
        APP_PROCESS = None

def run_git(repo, *args):
    return subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True)

def start_app(repo):
    global APP_PROCESS
    terminate_app()
    APP_PROCESS = subprocess.Popen(
        ["python3", "app.py"], cwd=str(repo),
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    time.sleep(2)

def test_closed_loop():
    global APP_PROCESS
    with tempfile.TemporaryDirectory() as temp_dir:
        temp_root = Path(temp_dir)
        test_target = temp_root / "target_app"
        shutil.copytree(SOURCE_TARGET, test_target, ignore=shutil.ignore_patterns("__pycache__", "app_errors.log", ".git"))

        subprocess.run(["git", "-C", str(test_target), "init"], check=True)
        subprocess.run(["git", "-C", str(test_target), "config", "user.name", "B3 Test"], check=True)
        subprocess.run(["git", "-C", str(test_target), "config", "user.email", "b3@example.com"], check=True)
        subprocess.run(["git", "-C", str(test_target), "add", "."], check=True)
        subprocess.run(["git", "-C", str(test_target), "commit", "-m", "Known-good baseline"], check=True)
        subprocess.run(["git", "-C", str(test_target), "tag", "known-good"], check=True)

        agent.TARGET_DIR = str(test_target)
        agent.LOG_PATH = str(test_target / "app_errors.log")
        original_app = (test_target / "app.py").read_text(encoding="utf-8")

        start_app(test_target)
        assert requests.get(f"{agent.APP_URL}/api/health", timeout=3).status_code == 200

        breaker = temp_root / "breaker.py"
        breaker.write_text(f"""
import subprocess
from pathlib import Path
target = Path({str(test_target)!r}) / "app.py"
healthy = 'os.environ.get("DB_URL", "sqlite:///prod.db")'
broken = '"postgres://demo_user:demo_password@localhost/broken_db"'
code = target.read_text()
code = code.replace(healthy, broken, 1)
target.write_text(code)
subprocess.run(["git", "-C", {str(test_target)!r}, "add", "app.py"], check=True)
subprocess.run(["git", "-C", {str(test_target)!r}, "commit", "-m", "Inject fault"], check=True)
""", encoding="utf-8")

        subprocess.run(["python3", str(breaker)], check=True)
        terminate_app()
        start_app(test_target)

        assert requests.get(f"{agent.APP_URL}/api/health", timeout=3).status_code == 500
        assert requests.get(f"{agent.APP_URL}/api/data", timeout=3).status_code == 500

        logs, diff, baseline = agent.get_evidence()
        succeeded, remediation_status = agent.remediate(baseline)
        assert succeeded, remediation_status
        assert agent.verify(pass_count=3)
        assert (test_target / "app.py").read_text(encoding="utf-8") == original_app

        agent.write_report(
            {"source": "e2e-test", "confidence": "high", "root_cause": "Bad database configuration", "evidence": "Both application endpoints returned HTTP 500."},
            "LLM not used.", remediation_status, logs, True
        )
        print("E2E closed-loop test passed.")

if __name__ == "__main__":
    try:
        test_closed_loop()
    finally:
        terminate_app()
