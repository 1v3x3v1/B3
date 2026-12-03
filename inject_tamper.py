import json

path = "service_config.json"
with open(path) as f:
    cfg = json.load(f)
cfg["timeout_ms"] = 1
with open(path, "w") as f:
    json.dump(cfg, f, indent=2)
print("[inject] tampered service_config.json (timeout_ms -> 1)")
