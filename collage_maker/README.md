# Historical Poster Collage Maker

This tool creates historical poster-style collages from user-defined images, with the ability to learn design inspiration from reference collages. 

## Features
- **AI Layout Generation**: Analyzes a reference image to extract composition (density, chaos, symmetry, overlap, rotation) and generates new unique polygon layouts that capture the artistic feeling without directly copying.
- **Image Filling**: Fills regions using different modes:
  - Single (one image fits region)
  - Grid (multiple images)
  - Mosaic (tiling)
- **Style Controls**: Configurable parameters for chaos, symmetry, density, overlap, and rotation variance.
- **Visual Overlays**: Vintage effects like color grading, sepia, film grain, and title overlays.
- **Streamlit UI**: An easy-to-use graphical interface.
- **Flexible Outputs**: Supports 1080p, 4K, and Poster size exports.

## Setup Instructions

1. Ensure you have Python 3.8+ installed.
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Run the Streamlit application:
   ```bash
   streamlit run app.py
   ```

## Usage
- Open the Streamlit web app.
- Provide a path to the root folder of your images (which contains subfolders for different historical periods).
- Optionally upload a reference image to base the layout off of.
- Tune the style sliders.
- Click "Generate Layout" and "Preview Collage".
- Export your final creation!
