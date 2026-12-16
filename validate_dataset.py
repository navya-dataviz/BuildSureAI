
from pathlib import Path

# Dataset location
DATASET = Path("data/raw/css-data")

splits = ["train", "valid", "test"]
image_extensions = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}

total_images = 0
total_labels = 0
all_issues = []

for split in splits:
    image_dir = DATASET / split / "images"
    label_dir = DATASET / split / "labels"

    images = [
        file for file in image_dir.iterdir()
        if file.suffix.lower() in image_extensions
    ]

    labels = list(label_dir.glob("*.txt"))

    image_names = {file.stem for file in images}
    label_names = {file.stem for file in labels}

    missing_labels = image_names - label_names
    extra_labels = label_names - image_names

    total_images += len(images)
    total_labels += len(labels)

    print(f"\n--- {split.upper()} ---")
    print("Images:", len(images))
    print("Labels:", len(labels))
    print("Images without labels:", len(missing_labels))
    print("Labels without images:", len(extra_labels))

    if missing_labels:
        all_issues.append(
            f"{split}: {len(missing_labels)} images without labels"
        )

    if extra_labels:
        all_issues.append(
            f"{split}: {len(extra_labels)} labels without images"
        )

    # Validate label contents
    for label_file in labels:
        with open(label_file, "r") as file:
            for line_number, line in enumerate(file, start=1):
                values = line.strip().split()

                if len(values) != 5:
                    all_issues.append(
                        f"{label_file}, line {line_number}: "
                        "Expected 5 values"
                    )
                    continue

                try:
                    class_id = int(values[0])
                    x, y, width, height = map(float, values[1:])
                except ValueError:
                    all_issues.append(
                        f"{label_file}, line {line_number}: "
                        "Invalid numeric value"
                    )
                    continue

                if not 0 <= class_id <= 9:
                    all_issues.append(
                        f"{label_file}, line {line_number}: "
                        f"Invalid class ID {class_id}"
                    )

                if not all(0 <= v <= 1 for v in [x, y, width, height]):
                    all_issues.append(
                        f"{label_file}, line {line_number}: "
                        "Coordinates outside 0 to 1"
                    )

                if width <= 0 or height <= 0:
                    all_issues.append(
                        f"{label_file}, line {line_number}: "
                        "Invalid bounding box size"
                    )

print("\n========== FINAL REPORT ==========")
print("Total images:", total_images)
print("Total label files:", total_labels)
print("Total issues:", len(all_issues))

if all_issues:
    print("\nFirst 15 issues:")
    for issue in all_issues[:15]:
        print("-", issue)
else:
    print("All checked annotations passed validation!")
