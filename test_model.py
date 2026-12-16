
from ultralytics import YOLO
import os

print("Loading trained YOLOv8n model...")

model = YOLO(
    r"F:\OneDrive\Construction_Risk_Intelligence\runs\site_risk\yolov8n_full_training\weights\best.pt"
)

print("\nChecking test dataset...")

test_path = r"F:\OneDrive\Construction_Risk_Intelligence\data\raw\css-data\test\images"

if not os.path.exists(test_path):
    print("ERROR: Test dataset not found!")
    raise SystemExit

print("Test dataset found!")
print("\nStarting final model evaluation...")

metrics = model.val(
    data=r"F:\OneDrive\Construction_Risk_Intelligence\data\construction_safety.yaml",
    split="test",
    imgsz=416,
    batch=4,
    device="cpu",
    workers=0,
    plots=True
)

print("\n========== FINAL TEST RESULTS ==========")

print(f"Precision: {metrics.box.mp:.4f}")
print(f"Recall: {metrics.box.mr:.4f}")
print(f"mAP50: {metrics.box.map50:.4f}")
print(f"mAP50-95: {metrics.box.map:.4f}")

print("\nFinal model testing completed!")
