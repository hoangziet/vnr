import numpy as np
import cv2
from shapely.geometry import Polygon, MultiPolygon, Point, box
from shapely.affinity import rotate, scale, translate
from scipy.spatial import Voronoi
import json
from svgpathtools import svg2paths

class LayoutGenerator:
    def __init__(self, width, height):
        self.width = width
        self.height = height
        self.base_box = box(0, 0, width, height)

    def analyze_reference(self, image_path):
        """
        Analyze a reference image to extract composition balance,
        density, symmetry, etc.
        Returns a dictionary of parameters that can be used for generation.
        """
        if not image_path:
            return {}
            
        img = cv2.imread(image_path, cv2.IMREAD_GRAYSCALE)
        if img is None:
            return {}
            
        # Detect edges
        edges = cv2.Canny(img, 100, 200)
        edge_density = np.sum(edges > 0) / (img.shape[0] * img.shape[1])
        
        # Estimate chaos vs symmetry based on left-right difference in edges
        mid = img.shape[1] // 2
        left_half = edges[:, :mid]
        right_half = cv2.flip(edges[:, -mid:], 1)
        
        diff = cv2.absdiff(left_half, right_half)
        asymmetry = np.sum(diff > 0) / (left_half.shape[0] * left_half.shape[1])
        
        # Map values to 0.0 - 1.0 range (heuristics)
        density = min(1.0, max(0.1, edge_density * 10))
        symmetry = max(0.0, 1.0 - (asymmetry * 5))
        chaos = min(1.0, asymmetry * 3)
        
        return {
            "density": density,
            "symmetry": symmetry,
            "chaos": chaos,
            "overlap": 0.1,  # Default or inferrable from region intersections (hard to do simply)
            "rotation_variance": chaos * 0.5
        }

    def _generate_points(self, num_points, chaos, symmetry):
        points = []
        
        if symmetry > 0.5:
            num_points_half = max(1, num_points // 2)
        else:
            num_points_half = num_points
            
        # Base grid or random based on chaos
        grid_dim = int(np.sqrt(num_points_half))
        grid_dim = max(1, grid_dim)
        
        step_x = self.width / (grid_dim + 1)
        step_y = self.height / (grid_dim + 1)
        
        for i in range(num_points_half):
            if chaos < 0.3:
                # More grid-like
                gx = (i % grid_dim) + 1
                gy = (i // grid_dim) + 1
                px = gx * step_x + np.random.uniform(-step_x*0.2, step_x*0.2)
                py = gy * step_y + np.random.uniform(-step_y*0.2, step_y*0.2)
            else:
                # Random
                px = np.random.uniform(0, self.width)
                py = np.random.uniform(0, self.height)
                
            points.append([px, py])
            
            if symmetry > 0.5:
                # Mirror point
                points.append([self.width - px, py])
                
        # To avoid bounding box issues with Voronoi, add dummy points far outside
        points += [[-self.width, -self.height], [2*self.width, -self.height],
                   [-self.width, 2*self.height], [2*self.width, 2*self.height]]
                   
        return np.array(points)

    def generate_ai_layout(self, params):
        """
        Generate polygons based on style controls using Voronoi tessellation.
        """
        chaos = params.get('chaos', 0.5)
        symmetry = params.get('symmetry', 0.0)
        density = params.get('density', 0.5)
        overlap = params.get('overlap', 0.0)
        rot_var = params.get('rotation_variance', 0.0)
        
        num_regions = int(10 + density * 40)
        
        points = self._generate_points(num_regions, chaos, symmetry)
        vor = Voronoi(points)
        
        polygons = []
        for region_idx in vor.point_region:
            region = vor.regions[region_idx]
            if not region or -1 in region:
                continue
            
            poly_points = [vor.vertices[i] for i in region]
            poly = Polygon(poly_points)
            
            # Clip by base box
            poly = poly.intersection(self.base_box)
            if not poly.is_empty and poly.area > 100:
                polygons.append(poly)
                
        # Apply modifiers
        final_polys = []
        for p in polygons:
            # Overlap (buffer)
            if overlap > 0:
                p = p.buffer(self.width * 0.05 * overlap)
            elif overlap < 0:
                p = p.buffer(self.width * 0.05 * overlap)
                
            # Rotation variance
            if rot_var > 0:
                angle = np.random.uniform(-45 * rot_var, 45 * rot_var)
                p = rotate(p, angle, origin='centroid')
                
            if p.geom_type == 'Polygon':
                final_polys.append(p)
            elif p.geom_type == 'MultiPolygon':
                for geom in p.geoms:
                    final_polys.append(geom)
                    
        return final_polys

    def generate_from_json(self, json_file):
        with open(json_file, 'r') as f:
            data = json.load(f)
        
        polys = []
        for item in data:
            coords = item.get('coordinates', [])
            if len(coords) >= 3:
                polys.append(Polygon(coords))
        return polys

    def generate_from_svg(self, svg_file):
        paths, _ = svg2paths(svg_file)
        polys = []
        for path in paths:
            # Sample path to get points
            num_samples = 50
            points = []
            for i in range(num_samples):
                t = i / (num_samples - 1)
                pt = path.point(t)
                points.append((pt.real, pt.imag))
            polys.append(Polygon(points))
        return polys

    def generate_star_layout(self, params):
        density = params.get('density', 0.5)
        num_slices = int(5 + density * 15)
        
        cx, cy = self.width / 2, self.height / 2
        max_radius = max(self.width, self.height)
        
        polys = []
        
        # Center star or polygon
        inner_radius = min(self.width, self.height) * 0.25
        star_points = []
        for i in range(num_slices * 2):
            angle = i * np.pi / num_slices
            r = inner_radius if i % 2 == 0 else inner_radius * 0.5
            px = cx + r * np.cos(angle)
            py = cy + r * np.sin(angle)
            star_points.append((px, py))
            
        center_poly = Polygon(star_points)
        polys.append(center_poly)
        
        # Radial slices
        for i in range(num_slices):
            angle1 = i * 2 * np.pi / num_slices
            angle2 = (i + 1) * 2 * np.pi / num_slices
            
            # The slice is bounded by the inner star points and the outer edge
            p1_inner = star_points[i * 2]
            p2_inner = star_points[(i * 2 + 1) % len(star_points)]
            p3_inner = star_points[(i * 2 + 2) % len(star_points)]
            
            p1_outer = (cx + max_radius * np.cos(angle1), cy + max_radius * np.sin(angle1))
            p2_outer = (cx + max_radius * np.cos(angle2), cy + max_radius * np.sin(angle2))
            
            slice_points = [p1_inner, p1_outer, p2_outer, p3_inner, p2_inner]
            slice_poly = Polygon(slice_points)
            slice_poly = slice_poly.intersection(self.base_box)
            
            if slice_poly.geom_type == 'Polygon':
                if not slice_poly.is_empty and slice_poly.area > 100:
                    polys.append(slice_poly)
            elif slice_poly.geom_type == 'MultiPolygon':
                for geom in slice_poly.geoms:
                    if not geom.is_empty and geom.area > 100:
                        polys.append(geom)
                
        return polys
