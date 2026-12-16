
from ultralytics import YOLO

models = {
    "Dataset Model": r"data/raw/results_yolov8n_100e/kaggle/working/runs/detect/train/weights/best.pt",
    "Smoke Test Model": r"runs/detect/runs/site_risk/yolov8n_smoke_test/weights/best.pt",
    "Full Training Model": r"runs/site_risk/yolov8n_full_training/weights/best.pt"
}

for name, path in models.items():
    print("\n------------------------------")
    print(name)
    print("------------------------------")

    try:
        model = YOLO(path)
        print("Classes:", model.names)
    except Exception as e:
        print("Error:", e)
