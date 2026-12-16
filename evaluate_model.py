
from ultralytics import YOLO

print("Loading trained YOLOv8n model...")

model = YOLO(
    "runs/detect/runs/site_risk/yolov8n_smoke_test/weights/best.pt"
)

print("Evaluating model on validation dataset...")

metrics = model.val(
    data="data/construction_safety.yaml",
    split="val",
    imgsz=416,
    batch=4,
    device="cpu",
    workers=0,
    plots=True,
    project="runs/site_risk",
    name="smoke_validation"
)

print("\n===== VALIDATION RESULTS =====")
print("Precision:", metrics.box.mp)
print("Recall:", metrics.box.mr)
print("mAP50:", metrics.box.map50)
print("mAP50-95:", metrics.box.map)
