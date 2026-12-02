import json, os, sys
import pandas as pd
from huggingface_hub import snapshot_download

DATASET_DIR = "./openrca2_lite_v1"
MANIFEST_FILE = os.path.join(DATASET_DIR, "MANIFEST.json")

def ensure_dataset():
    if not os.path.exists(MANIFEST_FILE):
        print("[openrca] downloading dataset...")
        snapshot_download("lincyaw/openrca2-lite-v1", repo_type="dataset", local_dir=DATASET_DIR)

def load_manifest():
    with open(MANIFEST_FILE) as f:
        return json.load(f)

def get_case_dir(case_name):
    return os.path.join(DATASET_DIR, case_name)

def read_abnormal_logs(case_dir):
    path = os.path.join(case_dir, "abnormal_logs.parquet")
    if os.path.exists(path):
        return pd.read_parquet(path)
    return None

def read_abnormal_metrics(case_dir):
    path = os.path.join(case_dir, "abnormal_metrics.parquet")
    if os.path.exists(path):
        return pd.read_parquet(path)
    return None

def get_ground_truth(case_dir):
    path = os.path.join(case_dir, "injection.json")
    if not os.path.exists(path):
        return None
    with open(path) as f:
        data = json.load(f)
    return data.get("root_cause_service") or data.get("root_services") or data.get("service")

def predict_root_cause(logs_df, metrics_df):
    if metrics_df is None or metrics_df.empty:
        return None
    for col in ["service", "service_name", "resource"]:
        if col in metrics_df.columns:
            return metrics_df[col].value_counts().index[0]
    return None

def main(limit=None):
    ensure_dataset()
    manifest = load_manifest()
    cases = manifest.get("cases", manifest) if isinstance(manifest, dict) else manifest
    if limit:
        cases = cases[:limit]

    correct = 0
    total = 0

    for case in cases:
        name = case if isinstance(case, str) else case.get("name") or case.get("case_id")
        if not name:
            continue
        case_dir = get_case_dir(name)
        if not os.path.isdir(case_dir):
            continue

        logs = read_abnormal_logs(case_dir)
        metrics = read_abnormal_metrics(case_dir)
        gt = get_ground_truth(case_dir)
        pred = predict_root_cause(logs, metrics)

        total += 1
        match = (pred == gt) if gt else False
        if match:
            correct += 1
        print(f"[OpenRCA] {name}: predicted={pred}, gt={gt} {'OK' if match else 'MISS'}")

    print("\n=== SUMMARY ===")
    print(f"Total cases: {total}")
    if total:
        print(f"Correct root cause: {correct} ({correct/total*100:.1f}%)")
    else:
        print("No cases run")

if __name__ == "__main__":
    limit = int(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1].isdigit() else 20
    main(limit)
