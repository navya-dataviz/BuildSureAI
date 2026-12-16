
from ultralytics import YOLO
from pathlib import Path

# 1. Load the existing trained model
model_path = r"runs\site_risk\yolov8n_full_training\weights\best.pt"

print("Loading trained YOLO model...")
model = YOLO(model_path)

# 2. Select validation images
image_folder = Path(r"data\raw\css-data\valid\images")

# Select the first 8 images
sample_images = list(image_folder.glob("*"))[:8]

if not sample_images:
    print("No images found. Check the dataset path.")
else:
    print(f"Images selected: {len(sample_images)}")

    # 3. Run object detection
    results = model.predict(
        source=[str(img) for img in sample_images],
        imgsz=416,
        conf=0.25,
        device="cpu",
        save=True,
        project="runs/inference",
        name="visual_check",
        exist_ok=True
    )

    print("\nVisual inference completed!")

    # 4. Display detected objects
    for result in results:
        print("\nImage:", Path(result.path).name)

        if result.boxes is not None:
            for box in result.boxes:
                class_id = int(box.cls[0])
                confidence = float(box.conf[0])

                class_name = model.names[class_id]

                print(
                    f"Detected: {class_name} "
                    f"| Confidence: {confidence:.2f}"
                )

    print("\nCheck the saved prediction images.")
