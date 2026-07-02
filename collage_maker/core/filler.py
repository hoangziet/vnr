import numpy as np
from PIL import Image, ImageDraw
import cv2
import random
from .utils import resize_to_fit

def _get_polygon_mask(polygon, width, height):
    mask = Image.new('L', (width, height), 0)
    draw = ImageDraw.Draw(mask)
    # Extract coordinates
    if polygon.geom_type == 'Polygon':
        coords = list(polygon.exterior.coords)
        draw.polygon(coords, fill=255)
    elif polygon.geom_type == 'MultiPolygon':
        for geom in polygon.geoms:
            coords = list(geom.exterior.coords)
            draw.polygon(coords, fill=255)
    return mask

def fill_polygon(canvas, polygon, image_paths, mode="single"):
    if not image_paths:
        return canvas
        
    width, height = canvas.size
    
    # Bounding box of the polygon
    minx, miny, maxx, maxy = polygon.bounds
    minx = max(0, int(np.floor(minx)))
    miny = max(0, int(np.floor(miny)))
    maxx = min(width, int(np.ceil(maxx)))
    maxy = min(height, int(np.ceil(maxy)))
    
    w = maxx - minx
    h = maxy - miny
    
    if w <= 0 or h <= 0:
        return canvas
        
    # Create a local canvas for the bounding box
    local_canvas = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    
    if mode == "single":
        img_path = random.choice(image_paths)
        try:
            img = Image.open(img_path).convert('RGBA')
            img = resize_to_fit(img, w, h)
            local_canvas.paste(img, (0, 0))
        except Exception as e:
            print(f"Error loading {img_path}: {e}")
            
    elif mode == "grid":
        # simple 2x2 grid
        grid_w, grid_h = w // 2, h // 2
        for i in range(2):
            for j in range(2):
                img_path = random.choice(image_paths)
                try:
                    img = Image.open(img_path).convert('RGBA')
                    img = resize_to_fit(img, grid_w, grid_h)
                    local_canvas.paste(img, (i*grid_w, j*grid_h))
                except Exception as e:
                    print(f"Error loading {img_path}: {e}")
                    
    elif mode == "mosaic":
        img_path = random.choice(image_paths)
        try:
            img = Image.open(img_path).convert('RGBA')
            # Tile size is a fraction of width
            tile_size = max(50, w // 4)
            img = resize_to_fit(img, tile_size, tile_size)
            for x in range(0, w, tile_size):
                for y in range(0, h, tile_size):
                    local_canvas.paste(img, (x, y))
        except Exception as e:
            print(f"Error loading {img_path}: {e}")
            
    # Masking with polygon
    mask_full = _get_polygon_mask(polygon, width, height)
    mask_crop = mask_full.crop((minx, miny, maxx, maxy))
    
    # Composite
    canvas.paste(local_canvas, (minx, miny), mask_crop)
    return canvas
