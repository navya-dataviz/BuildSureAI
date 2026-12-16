
from pathlib import Path
import pandas as pd

base = Path(__file__).resolve().parent

files = {
    "100 Epoch Model": base / "data/raw/results_yolov8n_100e/kaggle/working/runs/detect/train/results.csv",
    "Smoke Test Model": base / "runs/detect/runs/site_risk/yolov8n_smoke_test/results.csv",
    "Full Training Model": base / "runs/site_risk/yolov8n_full_training/results.csv"
}

for name, path in files.items():
    print("\n" + "=" * 65)
    print(name)

    if not path.exists():
        print("results.csv not found")
        continue

    df = pd.read_csv(path)
    df.columns = df.columns.str.strip()

    print("Total epochs:", len(df))

    metric_columns = [
        "metrics/precision(B)",
        "metrics/recall(B)",
        "metrics/mAP50(B)",
        "metrics/mAP50-95(B)"
    ]

    available = [c for c in metric_columns if c in df.columns]

    if available:
        print("\nBest recorded validation metrics:")
        for col in available:
            idx = df[col].idxmax()
            print(f"{col}: {df.loc[idx, col]:.4f} (epoch {idx + 1})")
    else:
        print("Metric columns not found.")
        print("Available columns:", list(df.columns))
