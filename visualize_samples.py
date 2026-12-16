
import cv2
import random
from pathlib import Path
import yaml

# Load dataset configuration
with open("data/construction_safety.yaml", "r") as file:
    config = yaml.safe_load(file)

dataset_path = Path(config["path"])
image_folder = dataset_path / "train" / "images"
label_folder = dataset_path / "train" / "labels"

class_names = config["names"]

# Select 5 random training images
images = list(image_folder.glob("*"))
selected_images = random.sample(images, min(5, len(images)))

# Create output folder
output_folder = Path("reports/label_checks")
output_folder.mkdir(parents=True, exist_ok=True)

for image_path in selected_images:

    image = cv2.imread(str(image_path))

    if image is None:
        continue

    height, width = image.shape[:2]

    label_path = label_folder / (image_path.stem + ".txt")

    with open(label_path, "r") as file:
        annotations = file.readlines()

    for annotation in annotations:

        values = annotation.strip().split()

        class_id = int(values[0])
        x_center, y_center, box_width, box_height = map(float, values[1:])

        # Convert normalized coordinates into pixels
        x1 = int((x_center - box_width / 2) * width)
        y1 = int((y_center - box_height / 2) * height)
        x2 = int((x_center + box_width / 2) * width)
        y2 = int((y_center + box_height / 2) * height)

        class_name = class_names[class_id]

        # Draw bounding box and class name
        cv2.rectangle(image, (x1, y1), (x2, y2), (0, 255, 0), 2)
        cv2.putText(
            image,
            class_name,
            (x1, max(y1 - 10, 20)),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.6,
            (0, 255, 0),
            2
        )

    output_path = output_folder / f"checked_{image_path.name}"
    cv2.imwrite(str(output_path), image)

print("Visualisation completed!")
print("Saved images in:", output_folder)

