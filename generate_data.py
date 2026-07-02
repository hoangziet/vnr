import os
import json
import glob

root = "/home/michael/Documents/VNR/VNRImage"
landing_page_dir = os.path.join(root, "landing_page")
os.makedirs(landing_page_dir, exist_ok=True)

subfolders = [f.path for f in os.scandir(root) if f.is_dir() and "landing_page" not in f.name and "collage_maker" not in f.name]
subfolders.sort()

data = []
for folder in subfolders:
    images = []
    for ext in ('*.png', '*.jpg', '*.jpeg', '*.PNG', '*.JPG', '*.JPEG'):
        images.extend(glob.glob(os.path.join(folder, ext)))
    if images:
        data.append({
            "period": os.path.basename(folder),
            "images": [img.replace(root + "/", "") for img in images]
        })

with open(os.path.join(landing_page_dir, "data.json"), "w") as f:
    json.dump(data, f, indent=2)
print("Generated data.json")
