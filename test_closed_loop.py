import subprocess
import time
import requests
import os

def run_test():
    print("Running E2E Closed Loop Test...")
    
    # 1. Start App
    app_process = subprocess.Popen(["python3", "app.py"], cwd="target_app")
    time.sleep(2)
    
    # 2. Verify Healthy
    r = requests.get("http://localhost:5000/api/health")
    assert r.status_code == 200, "App failed to start healthy"
    
    # 3. Break App
    subprocess.run(["python3", "breaker.py"], check=True)
    time.sleep(2)
    
    # 4. Verify Broken
    r = requests.get("http://localhost:5000/api/health")
    assert r.status_code == 500, "Breaker failed to break the app"
    
    # 5. Clean up
    app_process.terminate()
    print("Test Passed! Closed loop verified.")

if __name__ == "__main__":
    run_test()
