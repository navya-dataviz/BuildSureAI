import os

weight_path = r"F:\OneDrive\Construction_Risk_Intelligence\runs\site_risk\yolov8n_full_training\weights"

print("Checking trained model weights...\n")

for filename in ["best.pt", "last.pt"]:
    filepath = os.path.join(weight_path, filename)

    if os.path.exists(filepath):
        print(f"SUCCESS: {filename} found!")
        print(f"File size: {os.path.getsize(filepath) / (1024*1024):.2f} MB\n")
    else:
        print(f"ERROR: {filename} not found!")