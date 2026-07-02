import numpy as np
from PIL import Image

def resize_to_fit(image, width, height):
    """Resize image to fit cover (object-fit: cover equivalent)"""
    img_ratio = image.width / image.height
    target_ratio = width / height
    
    if img_ratio > target_ratio:
        # Image is wider, scale by height
        new_h = height
        new_w = int(new_h * img_ratio)
    else:
        # Image is taller, scale by width
        new_w = width
        new_h = int(new_w / img_ratio)
        
    img = image.resize((new_w, new_h), Image.Resampling.LANCZOS)
    
    # Crop to exact center
    left = (new_w - width) / 2
    top = (new_h - height) / 2
    right = (new_w + width) / 2
    bottom = (new_h + height) / 2
    
    return img.crop((left, top, right, bottom))
