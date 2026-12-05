import os
import subprocess

os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), "target_app"))

print("\033[93m[!] SIMULATING BAD DEPLOYMENT...\033[0m")

with open("app.py", "r") as f:
    code = f.read()

# Check if already broken
if "postgres://" in code:
    print("\033[91m[!] App is already broken. Resetting to healthy first...\033[0m")
    subprocess.run(["git", "checkout", "HEAD", "app.py"], capture_output=True)
    with open("app.py", "r") as f:
        code = f.read()

code = code.replace('os.environ.get("DB_URL", "sqlite:///prod.db")', '"postgres://bad_user:bad_pass@localhost/broken_db"')

with open("app.py", "w") as f:
    f.write(code)

subprocess.run(["git", "add", "app.py"])
subprocess.run(["git", "commit", "-m", "Update DB connection string"], capture_output=True)

print("\033[91m[X] BAD DEPLOYMENT COMPLETE. App is now broken.\033[0m")
