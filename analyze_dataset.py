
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
    counts = Counter()

    if not os.path.exists(label_path):
        print(f"\n{split}: Labels folder not found!")
        continue

    for filename in os.listdir(label_path):
        if filename.endswith(".txt"):
            with open(
                os.path.join(label_path, filename),
                "r"
            ) as file:
                for line in file:
                    values = line.strip().split()

                    if values:
                        class_id = int(values[0])
                        counts[class_id] += 1

    print(f"\n========== {split.upper()} DATASET ==========")

    for i, name in enumerate(classes):
        print(f"{name:18}: {counts[i]}")

    print("Total objects:", sum(counts.values()))
