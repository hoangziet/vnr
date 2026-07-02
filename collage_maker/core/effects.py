import numpy as np
from PIL import Image, ImageEnhance, ImageDraw, ImageFont
import cv2

def apply_sepia(image):
    # Convert PIL to cv2
    img_cv = cv2.cvtColor(np.array(image), cv2.COLOR_RGBA2BGRA)
    
    # Sepia filter matrix
    kernel = np.array([[0.272, 0.534, 0.131, 0],
                       [0.349, 0.686, 0.168, 0],
                       [0.393, 0.769, 0.189, 0],
                       [0, 0, 0, 1]])
                       
    # Apply
    res = cv2.transform(img_cv, kernel)
    # Clip values
    res = np.clip(res, 0, 255).astype(np.uint8)
    
    return Image.fromarray(cv2.cvtColor(res, cv2.COLOR_BGRA2RGBA))

def apply_film_grain(image, intensity=0.1):
    img_cv = np.array(image)
    h, w, c = img_cv.shape
    
    # Generate Gaussian noise
    noise = np.random.normal(0, 255 * intensity, (h, w, c)).astype(np.float32)
    
    # Keep alpha channel unchanged
    noisy_img = img_cv.astype(np.float32)
    noisy_img[:,:,:3] = noisy_img[:,:,:3] + noise[:,:,:3]
    
    noisy_img = np.clip(noisy_img, 0, 255).astype(np.uint8)
    return Image.fromarray(noisy_img)

def apply_color_grading(image, brightness=1.1, contrast=1.2, color=0.8):
    img = image.copy()
    img = ImageEnhance.Brightness(img).enhance(brightness)
    img = ImageEnhance.Contrast(img).enhance(contrast)
    img = ImageEnhance.Color(img).enhance(color)
    return img

def add_overlays(image, title="", subtitle=""):
    draw = ImageDraw.Draw(image)
    width, height = image.size
    
    try:
        # Try to load a nice font, fallback to default
        font_title = ImageFont.truetype("arial.ttf", int(height * 0.05))
        font_sub = ImageFont.truetype("arial.ttf", int(height * 0.03))
    except:
        font_title = ImageFont.load_default()
        font_sub = ImageFont.load_default()
        
    # Title at bottom center
    if title:
        # Use simple text length as textbbox is not always available in older PIL
        try:
            bbox = draw.textbbox((0,0), title, font=font_title)
            tw = bbox[2] - bbox[0]
            th = bbox[3] - bbox[1]
        except:
            tw, th = draw.textsize(title, font=font_title)
            
        x = (width - tw) / 2
        y = height - th - (height * 0.1)
        
        # Shadow
        draw.text((x+3, y+3), title, font=font_title, fill=(0,0,0,200))
        # Text
        draw.text((x, y), title, font=font_title, fill=(255,255,255,255))
        
    if subtitle:
        try:
            bbox = draw.textbbox((0,0), subtitle, font=font_sub)
            tw = bbox[2] - bbox[0]
            th = bbox[3] - bbox[1]
        except:
            tw, th = draw.textsize(subtitle, font=font_sub)
            
        x = (width - tw) / 2
        y = height - th - (height * 0.05)
        
        draw.text((x+2, y+2), subtitle, font=font_sub, fill=(0,0,0,200))
        draw.text((x, y), subtitle, font=font_sub, fill=(200,200,200,255))
        
    return image
