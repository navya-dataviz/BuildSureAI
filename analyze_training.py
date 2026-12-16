import pandas as pd

path = r"F:\OneDrive\Construction_Risk_Intelligence\runs\site_risk\yolov8n_full_training\results.csv"

df = pd.read_csv(path)
df.columns = df.columns.str.strip()

columns = [
    "epoch",
    "train/box_loss",
    "train/cls_loss",
    "val/box_loss",
    "val/cls_loss",
    "metrics/precision(B)",
    "metrics/recall(B)",
    "metrics/mAP50(B)",
    "metrics/mAP50-95(B)"
]

print("\nCOMPLETE TRAINING PERFORMANCE\n")
print(df[columns].to_string(index=False))