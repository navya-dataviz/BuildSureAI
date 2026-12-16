
import os
from collections import Counter

base = r"F:\OneDrive\Construction_Risk_Intelligence\data\raw\css-data"

classes = [
    "Hardhat", "Mask", "NO-Hardhat", "NO-Mask",
    "NO-Safety Vest", "Person", "Safety Cone",
    "Safety Vest", "machinery", "vehicle"
]

for split in ["train", "valid", "test"]:

    label_path = os.path.join(base, split, "labels")

    image_counts = Counter()
    size_counts = Counter()
    invalid = 0
    total = 0

    if not os.path.exists(label_path):
        print(f"{split}: Labels folder missing")
        continue

    for filename in os.listdir(label_path):

        if not filename.endswith(".txt"):
            continue

        with open(os.path.join(label_path, filename)) as f:

            for line in f:
                values = line.strip().split()

                if len(values) != 5:
                    invalid += 1
                    continue

                try:
                    cls, x, y, w, h = map(float, values)

                    if not cls.is_integer() or not 0 <= cls < 10:
                        invalid += 1
                        continue

                    if not all(0 <= v <= 1 for v in [x, y, w, h]) or w == 0 or h == 0:
                        invalid += 1
                        continue

                    cls = int(cls)
                    total += 1
                    image_counts[cls] += 1

                    area = w * h

                    if area < 0.01:
                        size_counts[cls, "Small"] += 1
                    elif area < 0.10:
                        size_counts[cls, "Medium"] += 1
                    else:
                        size_counts[cls, "Large"] += 1

                except ValueError:
                    invalid += 1

    print(f"\n========== {split.upper()} AUDIT ==========")
    print("Total valid annotations:", total)
    print("Invalid annotations:", invalid)

    print("\nClass-wise object sizes:")

    for i, name in enumerate(classes):
        print(
            f"{name:18} | "
            f"Small: {size_counts[i, 'Small']:5} | "
            f"Medium: {size_counts[i, 'Medium']:5} | "
            f"Large: {size_counts[i, 'Large']:5}"
        )
