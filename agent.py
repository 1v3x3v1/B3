import os
import time
import subprocess
import requests
import psutil
import json
from datetime import datetime
from groq import Groq

TARGET_DIR = os.path.abspath("target_app")
APP_URL = "http://localhost:5000"
LOG_PATH = os.path.join(TARGET_DIR, "app_errors.log")
REPORT_PATH = os.path.abspath("incident_report.md")

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GROQ_MODEL = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")
groq_client = Groq(api_key=GROQ_API_KEY) if GROQ_API_KEY else None

RED = "\033[91m"; GREEN = "\033[92m"; CYAN = "\033[96m"; YELLOW = "\033[93m"; RESET = "\033[0m"

def log(message, color=RESET):
    print(f"{color}[{datetime.now().strftime('%H:%M:%S')}] {message}{RESET}")

def run_git(*args):
    return subprocess.run(["git", "-C", TARGET_DIR, *args], capture_output=True, text=True, check=False)

def get_evidence(offset=0):
    logs = "No new application logs found."
    if os.path.isfile(LOG_PATH):
        with open(LOG_PATH, "r", errors="replace") as log_file:
            log_file.seek(offset)
            logs = log_file.read().strip()
            
    # Strict baseline check
    diff_result = run_git("diff", "HEAD~1", "HEAD")
    commit_result = run_git("rev-parse", "HEAD")
    diff = diff_result.stdout if diff_result.returncode == 0 else diff_result.stderr
    commit = commit_result.stdout.strip() if commit_result.returncode == 0 else ""
    return logs, diff, commit

def analyze_incident(logs, diff):
    fallback = {
        "root_cause": "Database configuration changed.",
        "evidence": "App returned 500 responses and recent code changed DB_URL.",
        "confidence": "medium",
        "source": "fallback",
    }

    if groq_client is None:
        return fallback, "LLM unavailable: No API key."

    prompt = (
        "Analyze the evidence below. Return JSON with exactly three keys: "
        '"root_cause", "evidence", "confidence". Do not include any other text.\n\n'
        f"Logs:\n{logs}\n\nDiff:\n{diff}"
    )

    try:
        response = groq_client.chat.completions.create(
            messages=[{"role": "user", "content": prompt}],
            model=GROQ_MODEL,
            temperature=0,
            response_format={"type": "json_object"},
        )
        result = json.loads(response.choices[0].message.content)
        
        # Schema validation
        required = {"root_cause", "evidence", "confidence"}
        if not required.issubset(result):
            raise ValueError("Incomplete LLM response")
            
        return {
            "root_cause": str(result["root_cause"]),
            "evidence": str(result["evidence"]),
            "confidence": str(result["confidence"]),
            "source": "llm",
        }, "Success"
    except Exception as exc:
        return fallback, f"LLM error or schema fail: {exc}"

def find_app_processes():
    processes = []
    for process in psutil.process_iter(["pid", "name", "cwd", "cmdline"]):
        try:
            cwd = process.info["cwd"]
            command = " ".join(process.info["cmdline"] or [])
            if not cwd or not command:
                continue
            same_dir = os.path.abspath(cwd) == os.path.abspath(TARGET_DIR)
            runs_app = "app.py" in command
            if same_dir and runs_app:
                processes.append(process)
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue
    return processes

def stop_app():
    procs = find_app_processes()
    for p in procs:
        try: p.terminate()
        except psutil.NoSuchProcess: pass
    _, alive = psutil.wait_procs(procs, timeout=5)
    for p in alive:
        try: p.kill()
        except psutil.NoSuchProcess: pass

def start_app():
    process = subprocess.Popen(
        ["python3", "app.py"], cwd=TARGET_DIR,
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
    )
    # Wait for startup
    for _ in range(20):
        try:
            requests.get(f"{APP_URL}/api/health", timeout=1)
            return process
        except requests.RequestException:
            time.sleep(0.5)
    process.terminate()
    raise RuntimeError("Flask failed to start.")

def remediate(commit_hash):
    if not commit_hash:
        return False, "No valid baseline commit found."
        
    valid_commit = run_git("cat-file", "-e", f"{commit_hash}^{{commit}}")
    if valid_commit.returncode != 0:
        return False, "Baseline commit is invalid."

    status = run_git("status", "--porcelain")
    if status.returncode == 0 and status.stdout.strip():
        return False, "Refusing rollback: working tree has unrelated changes."

    checkout = run_git("checkout", commit_hash, "--", "app.py")
    if checkout.returncode != 0:
        return False, f"Rollback failed: {checkout.stderr}"

    try:
        stop_app()
        start_app()
    except Exception as e:
        return False, f"Restart failed: {e}"

    return True, f"Restored app.py from {commit_hash[:7]}."

def verify(pass_count=3, timeout=3, delay=1):
    consecutive = 0
    attempts = 0
    while consecutive < pass_count and attempts < pass_count * 3:
        attempts += 1
        try:
            h = requests.get(f"{APP_URL}/api/health", timeout=timeout)
            d = requests.get(f"{APP_URL}/api/data", timeout=timeout)
            if h.status_code == 200 and d.status_code == 200:
                consecutive += 1
                log(f"Pass {consecutive}/{pass_count}: SUCCESS", GREEN)
            else:
                consecutive = 0
                log(f"Attempt {attempts}: HTTP {h.status_code}/{d.status_code}", RED)
        except requests.RequestException as e:
            consecutive = 0
            log(f"Attempt {attempts}: {e}", RED)
        time.sleep(delay)
    return consecutive == pass_count

def write_report(analysis, llm_status, remediation_status, logs, verified):
    status = "PASSED" if verified else "FAILED - ESCALATED TO HUMAN"
    report = f"""# INCIDENT REPORT
**Time:** {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
**Status:** {status}
**Detection:** /api/health

## Captured evidence
```text
{logs}
