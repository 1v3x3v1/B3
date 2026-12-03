import hashlib
import json
import os

BASELINE_FILE = "config_baseline.json"


def sha256(path):
    try:
        h = hashlib.sha256()
        with open(path, "rb") as f:
            for chunk in iter(lambda: f.read(65536), b""):
                h.update(chunk)
        return h.hexdigest()
    except Exception:
        return None


def build_baseline(paths, baseline_file=BASELINE_FILE):
    baseline = {}
    for p in paths:
        if os.path.exists(p):
            digest = sha256(p)
            if digest:
                baseline[p] = digest
    with open(baseline_file, "w") as f:
        json.dump(baseline, f, indent=2)
    return baseline


def load_baseline(baseline_file=BASELINE_FILE):
    if not os.path.exists(baseline_file):
        return {}
    try:
        with open(baseline_file) as f:
            return json.load(f)
    except Exception:
        return {}


def check_config(path, baseline_file=BASELINE_FILE):
    baseline = load_baseline(baseline_file)
    expected = baseline.get(path)
    if not expected:
        return None
    current = sha256(path)
    if current is None:
        return None
    if current != expected:
        return {"path": path, "expected": expected[:16], "found": current[:16]}
    return None


def restore_from_backup(path, backup_file):
    try:
        import shutil
        shutil.copy2(backup_file, path)
        return True
    except Exception:
        return False
