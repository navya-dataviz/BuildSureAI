
from pathlib import Path
from ultralytics import YOLO

base = Path(__file__).resolve().parent

models = [
    base / "data/raw/results_yolov8n_100e/kaggle/working/runs/detect/train/weights/best.pt",
    base / "runs/detect/runs/site_risk/yolov8n_smoke_test/weights/best.pt",
    base / "runs/site_risk/yolov8n_full_training/weights/best.pt"
]

for path in models:
    print("\n" + "=" * 60)
    print("MODEL:", path)

    if not path.exists():
        print("STATUS: FILE NOT FOUND")
        continue

    try:
        model = YOLO(str(path))
        print("STATUS: LOADED SUCCESSFULLY")
        print("TASK:", model.task)
        print("CLASSES:", model.names)

    except Exception as error:
        print("ERROR:", error)

print("\nMODEL CHECK COMPLETED")

