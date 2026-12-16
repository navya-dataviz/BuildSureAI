
from ultralytics import YOLO
from pathlib import Path
import cv2
import json

# =========================================================
# CONFIGURATION
# =========================================================

BASE_DIR = Path(__file__).resolve().parent

MODEL_PATH = (
    BASE_DIR / "runs" / "site_risk" /
    "yolov8n_full_training" / "weights" / "best.pt"
)

OUTPUT_DIR = BASE_DIR / "outputs" / "worker_monitoring"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

REPORT_PATH = OUTPUT_DIR / "worker_safety_report.json"

CONFIDENCE = 0.35

# Loaded only when this module is used independently.
model = None


# =========================================================
# HELPER: CHECK PPE-TO-PERSON ASSOCIATION
# =========================================================

def is_inside(person_box, object_box):
    px1, py1, px2, py2 = person_box
    ox1, oy1, ox2, oy2 = object_box

    center_x = (ox1 + ox2) / 2
    center_y = (oy1 + oy2) / 2

    return (
        px1 <= center_x <= px2
        and py1 <= center_y <= py2
    )


# =========================================================
# WORKER SAFETY MONITORING
# =========================================================

def monitor_workers(image_path, prediction=None, model_instance=None):
    """
    Generate worker-wise PPE reports.

    If prediction is supplied, reuse the existing YOLO result.
    Otherwise, run the model independently on image_path.
    """

    global model

    image_path = Path(image_path)

    if not image_path.exists():
        raise FileNotFoundError(f"Image not found: {image_path}")

    # Reuse the app's existing prediction whenever available.
    if prediction is None:
        active_model = model_instance or model

        if active_model is None:
            if not MODEL_PATH.exists():
                raise FileNotFoundError(
                    f"YOLO model weights not found: {MODEL_PATH}"
                )

            model = YOLO(str(MODEL_PATH))
            active_model = model

        prediction = active_model.predict(
            source=str(image_path),
            conf=CONFIDENCE,
            verbose=False,
            device="cpu"
        )[0]

    result = prediction
    class_names = result.names

    detections = []

    if result.boxes is not None:
        for box in result.boxes:
            class_id = int(box.cls[0])
            class_name = class_names[class_id]
            coordinates = box.xyxy[0].tolist()

            detections.append({
                "class": class_name,
                "box": coordinates,
                "confidence": float(box.conf[0])
            })

    # Identify detected people.
    workers = [
        detection for detection in detections
        if detection["class"] == "Person"
    ]

    reports = []

    # Assess PPE for each detected person.
    for index, worker in enumerate(workers, start=1):

        person_box = worker["box"]

        associated = [
            detection for detection in detections
            if detection["class"] != "Person"
            and is_inside(person_box, detection["box"])
        ]

        classes = [
            detection["class"] for detection in associated
        ]

        # Hardhat assessment
        if "NO-Hardhat" in classes:
            helmet = "Violation detected"
        elif "Hardhat" in classes:
            helmet = "PPE detected"
        else:
            helmet = "Unknown"

        # Safety vest assessment
        if "NO-Safety Vest" in classes:
            vest = "Violation detected"
        elif "Safety Vest" in classes:
            vest = "PPE detected"
        else:
            vest = "Unknown"

        # Mask assessment
        if "NO-Mask" in classes:
            mask = "Violation detected"
        elif "Mask" in classes:
            mask = "PPE detected"
        else:
            mask = "Unknown"

        violations = []

        if helmet == "Violation detected":
            violations.append("Missing Hardhat")

        if vest == "Violation detected":
            violations.append("Missing Safety Vest")

        if mask == "Violation detected":
            violations.append("Missing Mask")

        if violations:
            status = "UNSAFE"
        elif "Unknown" in [helmet, vest, mask]:
            status = "NEEDS REVIEW"
        else:
            status = "NO VIOLATION DETECTED"

        reports.append({
            "worker_id": index,
            "helmet": helmet,
            "safety_vest": vest,
            "mask": mask,
            "violations": violations,
            "status": status
        })

    # Save the latest worker report.
    with REPORT_PATH.open("w", encoding="utf-8") as file:
        json.dump(reports, file, indent=4)

    # Save annotated worker image.
    annotated = result.plot()

    output_path = OUTPUT_DIR / f"{image_path.stem}_worker_safety.jpg"
    cv2.imwrite(str(output_path), annotated)

    print(f"Workers detected: {len(reports)}")
    print(f"Worker report saved: {REPORT_PATH}")
    print(f"Annotated image saved: {output_path}")

    return reports
