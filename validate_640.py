
from ultralytics import YOLO

print("Loading existing trained model...")

model = YOLO(
    r"F:\OneDrive\Construction_Risk_Intelligence\runs\site_risk\yolov8n_full_training\weights\best.pt"
)

print("\nRunning validation at 640 resolution...")

metrics = model.val(
    data=r"F:\OneDrive\Construction_Risk_Intelligence\data\construction_safety.yaml",
    split="val",
    imgsz=640,
    batch=2,
    device="cpu",
    workers=0,
    plots=True,
    project=r"F:\OneDrive\Construction_Risk_Intelligence\runs\evaluation",
    name="validation_640",
    exist_ok=True
)

print("\n========== 640 RESOLUTION RESULTS ==========")

print("Precision:", metrics.box.mp)
print("Recall:", metrics.box.mr)
print("mAP50:", metrics.box.map50)
print("mAP50-95:", metrics.box.map)

print("\n640 resolution validation completed!")
