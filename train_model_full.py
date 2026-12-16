
from ultralytics import YOLO

print("Loading pretrained YOLOv8n model...")

model = YOLO("yolov8n.pt")

print("Starting full construction safety training...")

results = model.train(
    data="data/construction_safety.yaml",
    epochs=20,
    imgsz=416,
    batch=4,
    device="cpu",
    workers=0,
    pretrained=True,
    patience=8,
    project="F:/OneDrive/Construction_Risk_Intelligence/runs/site_risk",
    name="yolov8n_full_training",
    exist_ok=True,
    plots=True,
    save=True
)

print("\nFull training completed!")
print("Check the weights folder for best.pt and last.pt")
