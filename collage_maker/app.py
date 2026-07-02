import streamlit as st
import os
import glob
import random
from PIL import Image, ImageDraw
import json
import numpy as np
from core import LayoutGenerator, fill_polygon
from core import apply_sepia, apply_film_grain, apply_color_grading, add_overlays

st.set_page_config(page_title="Historical Poster Collage Maker", layout="wide")

st.title("Historical Poster Collage Maker")

# Sidebar
st.sidebar.header("1. Input Configuration")
root_dir = st.sidebar.text_input("Root Image Folder Path", value="/home/michael/Documents/VNR/VNRImage")

# Find subfolders
subfolders = []
if os.path.exists(root_dir):
    subfolders = [f.path for f in os.scandir(root_dir) if f.is_dir()]
    subfolders.sort() # Ensure chronological order

st.sidebar.text(f"Found {len(subfolders)} periods (subfolders)")

ref_image = st.sidebar.file_uploader("Reference Image (Optional)", type=["png", "jpg", "jpeg"])

st.sidebar.header("2. Layout Settings")
layout_mode = st.sidebar.selectbox("Layout Mode", ["Star Layout", "AI Layout", "Manual (JSON)", "SVG Parsing"])
if layout_mode == "Manual (JSON)":
    json_file = st.sidebar.file_uploader("Upload Layout JSON", type=["json"])
elif layout_mode == "SVG Parsing":
    svg_file = st.sidebar.file_uploader("Upload SVG File", type=["svg"])

st.sidebar.subheader("AI / Star Layout Controls")
chaos = st.sidebar.slider("Chaos (Irregularity)", 0.0, 1.0, 0.5)
symmetry = st.sidebar.slider("Symmetry", 0.0, 1.0, 0.0)
density = st.sidebar.slider("Density (Region count)", 0.0, 1.0, 0.5)
overlap = st.sidebar.slider("Overlap", -0.5, 0.5, 0.0)
rotation = st.sidebar.slider("Rotation Variance", 0.0, 1.0, 0.0)

st.sidebar.header("3. Image Filling")
fill_mode = st.sidebar.selectbox("Fill Mode", ["single", "grid", "mosaic"])

st.sidebar.header("4. Visual Overlays")
use_sepia = st.sidebar.checkbox("Sepia", value=False)
use_grain = st.sidebar.checkbox("Film Grain", value=True)
use_grading = st.sidebar.checkbox("Color Grading", value=True)
title = st.sidebar.text_input("Title Text", value="HISTORICAL ARCHIVE")
subtitle = st.sidebar.text_input("Subtitle Text", value="Preserving Memories")

st.sidebar.header("5. Output Settings")
size_preset = st.sidebar.selectbox("Canvas Size", ["1080p (1920x1080)", "4K (3840x2160)", "Poster (2400x3600)"])

if size_preset == "1080p (1920x1080)":
    canvas_w, canvas_h = 1920, 1080
elif size_preset == "4K (3840x2160)":
    canvas_w, canvas_h = 3840, 2160
else:
    canvas_w, canvas_h = 2400, 3600

# Main Area
if st.button("Generate Collage"):
    if not subfolders:
        st.error("No image subfolders found in the provided root directory.")
    else:
        with st.spinner("Generating Layout..."):
            generator = LayoutGenerator(canvas_w, canvas_h)
            
            ai_params = {
                "chaos": chaos,
                "symmetry": symmetry,
                "density": density,
                "overlap": overlap,
                "rotation_variance": rotation
            }
            
            if ref_image is not None and layout_mode == "AI Layout":
                temp_ref = "temp_ref.png"
                with open(temp_ref, "wb") as f:
                    f.write(ref_image.read())
                extracted_params = generator.analyze_reference(temp_ref)
                st.info(f"Learned parameters from reference: {extracted_params}")
                for k, v in extracted_params.items():
                    ai_params[k] = (ai_params[k] + v) / 2
                    
            polygons = []
            if layout_mode == "Star Layout":
                polygons = generator.generate_star_layout(ai_params)
            elif layout_mode == "AI Layout":
                polygons = generator.generate_ai_layout(ai_params)
            elif layout_mode == "Manual (JSON)" and json_file:
                temp_json = "temp.json"
                with open(temp_json, "wb") as f:
                    f.write(json_file.read())
                polygons = generator.generate_from_json(temp_json)
            elif layout_mode == "SVG Parsing" and svg_file:
                temp_svg = "temp.svg"
                with open(temp_svg, "wb") as f:
                    f.write(svg_file.read())
                polygons = generator.generate_from_svg(temp_svg)
                
            if not polygons:
                st.warning("No polygons generated. Try adjusting layout settings.")
            else:
                st.success(f"Generated {len(polygons)} regions.")
                
                canvas = Image.new('RGBA', (canvas_w, canvas_h), (20, 20, 20, 255))
                debug_canvas = Image.new('RGBA', (canvas_w, canvas_h), (255, 255, 255, 255))
                debug_draw = ImageDraw.Draw(debug_canvas)
                
                progress = st.progress(0)
                layout_export = []
                
                for idx, poly in enumerate(polygons):
                    # Sequential folder assignment
                    period_folder = subfolders[idx % len(subfolders)]
                    
                    # Gather images correctly
                    img_files = []
                    for ext in ('*.png', '*.jpg', '*.jpeg', '*.PNG', '*.JPG', '*.JPEG'):
                        img_files.extend(glob.glob(os.path.join(period_folder, ext)))
                    
                    if img_files:
                        canvas = fill_polygon(canvas, poly, img_files, mode=fill_mode)
                        
                    if poly.geom_type == 'Polygon':
                        coords = list(poly.exterior.coords)
                        debug_draw.polygon(coords, outline="red", width=5)
                        cx, cy = poly.centroid.x, poly.centroid.y
                        debug_draw.text((cx, cy), f"Region {idx}\n{os.path.basename(period_folder)}", fill="blue")
                        layout_export.append({
                            "region_id": idx,
                            "folder": os.path.basename(period_folder),
                            "coordinates": coords
                        })
                    
                    progress.progress((idx + 1) / len(polygons))
                    
                st.write("Applying Visual Effects...")
                if use_grading:
                    canvas = apply_color_grading(canvas)
                if use_sepia:
                    canvas = apply_sepia(canvas)
                if use_grain:
                    canvas = apply_film_grain(canvas)
                    
                canvas = add_overlays(canvas, title, subtitle)
                
                out_png = "final_collage.png"
                canvas.save(out_png)
                debug_png = "debug_layout.png"
                debug_canvas.save(debug_png)
                with open("layout.json", "w") as f:
                    json.dump(layout_export, f, indent=2)
                
                col1, col2 = st.columns(2)
                with col1:
                    st.image(out_png, caption="Final Collage", use_column_width=True)
                with col2:
                    st.image(debug_png, caption="Debug Layout", use_column_width=True)
                    
                st.download_button("Download Collage", data=open(out_png, "rb"), file_name="collage.png", mime="image/png")
                st.download_button("Download Layout Data", data=open("layout.json", "rb"), file_name="layout.json", mime="application/json")
