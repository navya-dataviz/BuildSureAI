from ultralytics import YOLO

print("Loading trained YOLOv8n model...")

model = YOLO(
    r"F:\OneDrive\Construction_Risk_Intelligence\runs\site_risk\yolov8n_full_training\weights\best.pt"
)

print("\nStarting model validation...")

metrics = model.val(
    data=r"F:\OneDrive\Construction_Risk_Intelligence\data\construction_safety.yaml",
    imgsz=416,
    batch=4,
    device="cpu",
    workers=0,
    plots=True
)

print("\n========== MODEL PERFORMANCE ==========")

print("Precision:", metrics.box.mp)
print("Recall:", metrics.box.mr)
print("mAP50:", metrics.box.map50)
print("mAP50-95:", metrics.box.map)

print("\nValidation completed successfully!")