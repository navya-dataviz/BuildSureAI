
from ultralytics import YOLO
from pathlib import Path
from collections import Counter
import cv2

# ----------------------------------
# CONFIGURATION
# ----------------------------------

MODEL_PATH = (
    "runs/site_risk/yolov8n_full_training/"
    "weights/best.pt"
)

OUTPUT_DIR = Path("outputs/ppe_detection")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

CONFIDENCE = 0.35

# PPE violation classes
VIOLATION_CLASSES = [
    "NO-Hardhat",
    "NO-Mask",
    "NO-Safety Vest"
]

# ----------------------------------
# LOAD MODEL
# ----------------------------------

print("\nLoading PPE Detection Model...")

model = YOLO(MODEL_PATH)

print("Model loaded successfully!")
print("Available classes:", model.names)


# ----------------------------------
# PPE DETECTION FUNCTION
# ----------------------------------

def detect_ppe(image_path):

    image_path = Path(image_path)

    if not image_path.exists():
        print("Error: Image file not found!")
        return

    results = model.predict(
        source=str(image_path),
        conf=CONFIDENCE,
        verbose=False
    )

    result = results[0]

    # Count detected classes
    detected_objects = Counter()

    for box in result.boxes:
        class_id = int(box.cls[0])
        class_name = model.names[class_id]

        detected_objects[class_name] += 1

    # ----------------------------------
    # GENERATE SAFETY REPORT
    # ----------------------------------

    violations = {
        name: count
        for name, count in detected_objects.items()
        if name in VIOLATION_CLASSES
    }

    total_violations = sum(violations.values())

    print("\n========== PPE SAFETY REPORT ==========")

    print("\nDETECTED OBJECTS:")

    if detected_objects:
        for name, count in detected_objects.items():
            print(f"{name}: {count}")
    else:
        print("No objects detected.")

    print("\nSAFETY VIOLATIONS:")

    if violations:
        for name, count in violations.items():
            print(f"WARNING: {name}: {count}")
    else:
        print("No PPE violation classes detected.")

    print("\nTOTAL DETECTED VIOLATIONS:", total_violations)

    # ----------------------------------
    # SAVE ANNOTATED IMAGE
    # ----------------------------------

    annotated_image = result.plot()

    output_path = OUTPUT_DIR / f"{image_path.stem}_ppe_result.jpg"

    cv2.imwrite(str(output_path), annotated_image)

    print("\nAnnotated image saved at:")
    print(output_path.resolve())

    print("\n=======================================")

    return {
        "detected_objects": dict(detected_objects),
        "violations": violations,
        "total_violations": total_violations,
        "output_image": str(output_path)
    }


# ----------------------------------
# RUN DETECTION
# ----------------------------------

if __name__ == "__main__":

    print("\n========== PPE DETECTION ENGINE ==========")

    image_path = input(
        "\nEnter construction site image path: "
    ).strip().strip('"')

    report = detect_ppe(image_path)

    if report:
        print("\nPPE Detection completed successfully!")
