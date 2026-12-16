
from ultralytics import YOLO

print("Loading pretrained YOLOv8n model...")

# Load official pretrained weights
model = YOLO("yolov8n.pt")

print("Starting a small training test...")

results = model.train(
    data="data/construction_safety.yaml",
    epochs=2,
    imgsz=416,
    batch=4,
    device="cpu",
    workers=0,
    fraction=0.1,
    pretrained=True,
    project="runs/site_risk",
    name="yolov8n_smoke_test",
    exist_ok=True,
    plots=True
)

print("Training test completed!")
print("Results saved in runs/site_risk/yolov8n_smoke_test")
