import os
import subprocess
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent
TARGET_DIR = ROOT_DIR / "target_app"
APP_FILE = TARGET_DIR / "app.py"

print("\033[93m[!] SIMULATING BAD DEPLOYMENT...\033[0m")

code = APP_FILE.read_text(encoding="utf-8")
healthy_line = 'os.environ.get("DB_URL", "sqlite:///prod.db")'
broken_line = '"postgres://demo_user:demo_password@localhost/broken_db"'

if broken_line in code:
    print("\033[91m[!] App is already broken; restarting the demo baseline...\033[0m")
    reset = subprocess.run(["git", "-C", str(TARGET_DIR), "checkout", "HEAD", "--", "app.py"], capture_output=True, text=True)
    if reset.returncode != 0:
        raise RuntimeError(reset.stderr)
    code = APP_FILE.read_text(encoding="utf-8")

if healthy_line not in code:
    raise RuntimeError("Could not find the expected DB_URL configuration line.")

code = code.replace(healthy_line, broken_line)
APP_FILE.write_text(code, encoding="utf-8")

subprocess.run(["git", "-C", str(TARGET_DIR), "add", "app.py"], check=True)
commit = subprocess.run(["git", "-C", str(TARGET_DIR), "commit", "-m", "Simulate bad database deployment"], capture_output=True, text=True)

if commit.returncode != 0:
    raise RuntimeError(f"Could not create the bad deployment commit: {commit.stderr}")

print("\033[91m[X] BAD DEPLOYMENT COMPLETE.\033[0m")
print("Restart target_app/app.py before running the breaker, or use the test.")
