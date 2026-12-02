from fastapi import FastAPI
from fastapi.responses import HTMLResponse
import json

app = FastAPI()
METRICS_FILE = "mock_metrics.json"

@app.get("/", response_class=HTMLResponse)
def index():
    with open("dashboard/templates/index.html") as f:
        return f.read()

@app.get("/api/metrics")
def metrics():
    with open(METRICS_FILE) as f:
        return json.load(f)
