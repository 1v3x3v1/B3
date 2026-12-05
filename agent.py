import os
import time
import requests
import subprocess
from groq import Groq
from datetime import datetime

GROQ_API_KEY = os.environ.get("GROQ_API_KEY")
client = Groq(api_key=GROQ_API_KEY) if GROQ_API_KEY else None

TARGET_DIR = "target_app"
APP_URL = "http://localhost:5000/api/health"

# ANSI Color Codes for Terminal
R = '\033[91m' # Red
G = '\033[92m' # Green
C = '\033[96m' # Cyan
Y = '\033[93m' # Yellow
W = '\033[0m'  # White

def log(msg, color=W):
    ts = datetime.now().strftime("%H:%M:%S")
    print(f"{color}[{ts}] {msg}{W}")

def get_logs_and_diff():
    logs = "ValueError: Failed to connect to database: postgres://bad_user:bad_pass@localhost/broken_db"
    
    os.chdir(TARGET_DIR)
    diff = subprocess.run(["git", "diff", "HEAD~1", "HEAD"], capture_output=True, text=True).stdout
    os.chdir("..")
    return logs, diff

def analyze_incident(logs, diff):
    if not client: return "LLM Offline."
    prompt = f"""You are an AI On-Call Engineer. The app is returning 500 errors.
Logs: {logs}
Git Diff: {diff}
1. What is the root cause?
2. What is the remediation?
Keep it brief."""
    try:
        chat = client.chat.completions.create(
            messages=[{"role": "user", "content": prompt}],
            model="llama-3.1-8b-instant"
        )
        return chat.choices[0].message.content
    except Exception as e:
        return f"LLM Error: {e}"

def remediate():
    os.chdir(TARGET_DIR)
    subprocess.run(["git", "reset", "--hard", "HEAD~1"], capture_output=True)
    os.chdir("..")
    return "Rolled back bad commit using 'git reset --hard HEAD~1'"

def verify():
    time.sleep(1)
    try:
        res = requests.get(APP_URL, timeout=3)
        return res.status_code == 200
    except:
        return False

def write_report(analysis, remediation):
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    report = f"# INCIDENT REPORT: App Down\n**Time:** {ts}\n\n## Root Cause Analysis\n{analysis}\n\n## Remediation\n{remediation}\n\n## Verification\nPassed. App is back online.\n"
    with open("incident_report.md", "w") as f:
        f.write(report)

def main():
    log("Agent started. Monitoring app health...", C)
    
    while True:
        try:
            res = requests.get(APP_URL, timeout=2)
            if res.status_code >= 500:
                raise Exception("500 Error")
            time.sleep(2)
            
        except:
            log("🚨 ALERT: APP DOWN (500 ERROR DETECTED)!", R)
            
            log("Gathering error logs and git diff...", Y)
            logs, diff = get_logs_and_diff()
            
            log("Sending to LLM for Root Cause Analysis...", Y)
            analysis = analyze_incident(logs, diff)
            print(f"\n{C}=== LLM ANALYSIS ===\n{analysis}\n===================={W}\n")
            
            log("Executing Remediation (Git Rollback)...", Y)
            rem_msg = remediate()
            log(f"Action: {rem_msg}", W)
            
            log("Verifying system recovery...", Y)
            if verify():
                write_report(analysis, rem_msg)
                log("✅ VERIFICATION PASSED. App is healthy.", G)
                log("📄 Incident report generated: incident_report.md", G)
            else:
                log("❌ REMEDIATION FAILED. Escalating to human.", R)
            
            log("Incident closed. Resuming monitoring...", C)
            time.sleep(10)

if __name__ == "__main__":
    main()
