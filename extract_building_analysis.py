#!/usr/bin/env python3
"""
Advanced USDZ Data Extractor - Building Analysis
Extracts and separates data by building parts with:
- External walls (perimeter walls)
- Party walls (walls shared between buildings)
- Separate calculations per building part
- Total areas and wall lengths
"""

import os
import csv
import math
from collections import defaultdict
from pathlib import Path

try:
    import pxr.Usd as Usd
    import pxr.UsdGeom as UsdGeom
except ImportError:
    print("Error: USD libraries not installed. Install with: pip install usd-core")
    exit(1)


class BuildingAnalyzer:
    def __init__(self, usdz_file_path):
        self.usdz_file = usdz_file_path
        self.walls = []
        self.windows = []
        self.doors = []
        self.building_parts = defaultdict(lambda: {
            'walls': [],
            'windows': [],
            'doors': [],
            'external_walls': [],
            'party_walls': [],
            'total_wall_length': 0,
            'total_wall_area': 0,
            'external_wall_length': 0,
            'party_wall_length': 0,
            'floor_area': 0
        })
        self.floor_elements = []
        
    def extract_data(self):
        """Main extraction method"""
        try:
            stage = Usd.Stage.Open(self.usdz_file)
            if not stage:
                print(f"Error: Could not open {self.usdz_file}")
                return False
            
            print(f"Successfully opened: {self.usdz_file}")
            print("Traversing scene graph...")
            
            # Traverse and collect all elements
            self.traverse_prim(stage.GetPseudoRoot())
            
            # Analyze walls to detect building parts and wall types
            self.analyze_walls()
            
            # Calculate building part data
            self.calculate_building_data()
            
            return True
        
        except Exception as e:
            print(f"Error: {e}")
            return False
    
    def traverse_prim(self, prim, depth=0):
        """Recursively traverse USD primitives"""
        try:
            prim_path = str(prim.GetPath())
            prim_name = str(prim_path).lower()
            
            # Get geometric bounds
            try:
                bbox_cache = UsdGeom.BBoxCache(Usd.TimeCode.Default(), ["default"])
                bounds = bbox_cache.ComputeWorldBound(prim)
                range_obj = bounds.GetRange()
                
                if not range_obj.IsEmpty():
                    min_pt = range_obj.GetMin()
                    max_pt = range_obj.GetMax()
                    
                    width = abs(max_pt[0] - min_pt[0])
                    height = abs(max_pt[2] - min_pt[2])
                    depth_val = abs(max_pt[1] - min_pt[1])
                    
                    element_data = {
                        'name': prim_path,
                        'type': 'unknown',
                        'width': round(width, 3),
                        'height': round(height, 3),
                        'depth': round(depth_val, 3),
                        'position': {
                            'x': round(min_pt[0], 3),
                            'y': round(min_pt[1], 3),
                            'z': round(min_pt[2], 3)
                        },
                        'area': round(width * height, 3)
                    }
                    
                    # Classify elements
                    if 'wall' in prim_name:
                        element_data['type'] = 'wall'
                        self.walls.append(element_data)
                        print(f"Found wall: {prim_path} - W:{width:.2f} H:{height:.2f}")
                    
                    elif 'window' in prim_name:
                        element_data['type'] = 'window'
                        self.windows.append(element_data)
                        print(f"Found window: {prim_path} - W:{width:.2f} H:{height:.2f}")
                    
                    elif 'door' in prim_name:
                        element_data['type'] = 'door'
                        self.doors.append(element_data)
                        print(f"Found door: {prim_path} - W:{width:.2f} H:{height:.2f}")
                    
                    elif 'floor' in prim_name:
                        element_data['type'] = 'floor'
                        self.floor_elements.append(element_data)
                        print(f"Found floor: {prim_path} - Area:{element_data['area']:.2f}m²")
            
            except:
                pass
            
            # Process children
            for child in prim.GetChildren():
                self.traverse_prim(child, depth + 1)
        
        except:
            pass
    
    def analyze_walls(self):
        """Analyze walls to determine if they are external or party walls"""
        
        print("\n" + "="*80)
        print("ANALYZING WALL TYPES")
        print("="*80)
        
        # Sort walls by position to detect building parts
        wall_groups = self.cluster_walls()
        
        print(f"\nDetected {len(wall_groups)} building part(s)")
        
        # For each group, determine external vs party walls
        for group_idx, group in enumerate(wall_groups.items()):
            building_name, walls_in_group = group
            
            for wall in walls_in_group:
                # Classify as external or party wall
                wall_type = self.determine_wall_type(wall, walls_in_group)
                wall['wall_type'] = wall_type
                
                # Add to building part
                self.building_parts[building_name]['walls'].append(wall)
                
                if wall_type == 'external':
                    self.building_parts[building_name]['external_walls'].append(wall)
                elif wall_type == 'party':
                    self.building_parts[building_name]['party_walls'].append(wall)
    
    def cluster_walls(self):
        """Cluster walls into building parts based on proximity"""
        
        if not self.walls:
            return {}
        
        # Simple clustering: check if walls overlap or are close in Y-axis
        clusters = defaultdict(list)
        used = set()
        cluster_idx = 0
        
        for wall in self.walls:
            if id(wall) in used:
                continue
            
            # Start new cluster
            current_cluster = [wall]
            used.add(id(wall))
            
            # Find connected walls
            for other_wall in self.walls:
                if id(other_wall) in used:
                    continue
                
                # Check if walls are connected/adjacent
                if self.walls_connected(wall, other_wall):
                    current_cluster.append(other_wall)
                    used.add(id(other_wall))
            
            # Name the building part
            if len(clusters) == 0:
                building_name = "Main"
            else:
                building_name = f"Extension_{len(clusters)}"
            
            clusters[building_name] = current_cluster
        
        return clusters
    
    def walls_connected(self, wall1, wall2):
        """Check if two walls are part of the same building (connected)"""
        
        # Simple heuristic: walls in same Y-range are in same building
        y1 = wall1['position']['y']
        y2 = wall2['position']['y']
        
        # If Y positions are within 1 meter, consider them part of same building
        return abs(y1 - y2) < 1.0
    
    def determine_wall_type(self, wall, building_walls):
        """Determine if a wall is external or party wall"""
        
        # External walls are on the perimeter
        # Party walls are internal or shared with other buildings
        
        wall_x = wall['position']['x']
        wall_y = wall['position']['y']
        
        # Get min/max coordinates of building
        x_coords = [w['position']['x'] for w in building_walls]
        y_coords = [w['position']['y'] for w in building_walls]
        
        min_x, max_x = min(x_coords), max(x_coords)
        min_y, max_y = min(y_coords), max(y_coords)
        
        # Check if wall is on the perimeter
        tolerance = 0.5
        is_on_perimeter = (
            abs(wall_x - min_x) < tolerance or
            abs(wall_x - max_x) < tolerance or
            abs(wall_y - min_y) < tolerance or
            abs(wall_y - max_y) < tolerance
        )
        
        if is_on_perimeter:
            return 'external'
        else:
            return 'party'
    
    def calculate_building_data(self):
        """Calculate totals for each building part"""
        
        print("\n" + "="*80)
        print("CALCULATING BUILDING DATA")
        print("="*80)
        
        for building_name, data in self.building_parts.items():
            # Calculate total wall length (perimeter)
            total_wall_length = sum(w['width'] for w in data['walls'])
            data['total_wall_length'] = round(total_wall_length, 3)
            
            # Calculate total wall area
            total_wall_area = sum(w['area'] for w in data['walls'])
            data['total_wall_area'] = round(total_wall_area, 3)
            
            # Calculate external wall length
            external_length = sum(w['width'] for w in data['external_walls'])
            data['external_wall_length'] = round(external_length, 3)
            
            # Calculate party wall length
            party_length = sum(w['width'] for w in data['party_walls'])
            data['party_wall_length'] = round(party_length, 3)
            
            # Add window and door data to building parts
            for window in self.windows:
                # Assign to nearest building
                data['windows'].append(window)
            
            for door in self.doors:
                data['doors'].append(door)
            
            # Calculate floor area
            for floor in self.floor_elements:
                data['floor_area'] += floor['area']
            data['floor_area'] = round(data['floor_area'], 3)
            
            print(f"\n{building_name}:")
            print(f"  Walls: {len(data['walls'])} total")
            print(f"    - External walls: {len(data['external_walls'])} ({data['external_wall_length']}m)")
            print(f"    - Party walls: {len(data['party_walls'])} ({data['party_wall_length']}m)")
            print(f"  Total wall area: {data['total_wall_area']} m²")
            print(f"  Total perimeter length: {data['total_wall_length']}m")
            print(f"  Floor area: {data['floor_area']} m²")
            print(f"  Windows: {len(data['windows'])}")
            print(f"  Doors: {len(data['doors'])}")
    
    def export_to_csv(self, output_file):
        """Export all data to CSV"""
        
        try:
            with open(output_file, 'w', newline='') as csvfile:
                writer = csv.writer(csvfile)
                
                # Summary section
                writer.writerow(['BUILDING SUMMARY'])
                writer.writerow([])
                writer.writerow(['Building Part', 'Total Walls', 'External Walls', 'Party Walls', 
                               'Perimeter Length (m)', 'External Wall Length (m)', 'Party Wall Length (m)',
                               'Total Wall Area (m²)', 'Floor Area (m²)', 'Windows', 'Doors'])
                
                for building_name, data in self.building_parts.items():
                    writer.writerow([
                        building_name,
                        len(data['walls']),
                        len(data['external_walls']),
                        len(data['party_walls']),
                        data['total_wall_length'],
                        data['external_wall_length'],
                        data['party_wall_length'],
                        data['total_wall_area'],
                        data['floor_area'],
                        len(data['windows']),
                        len(data['doors'])
                    ])
                
                # Detailed walls section
                writer.writerow([])
                writer.writerow(['DETAILED WALL DATA'])
                writer.writerow([])
                writer.writerow(['Building Part', 'Wall Name', 'Type', 'Width (m)', 'Height (m)', 
                               'Depth (m)', 'Area (m²)', 'Position X', 'Position Y', 'Position Z'])
                
                for building_name, data in self.building_parts.items():
                    for wall in data['walls']:
                        writer.writerow([
                            building_name,
                            wall['name'],
                            wall['wall_type'],
                            wall['width'],
                            wall['height'],
                            wall['depth'],
                            wall['area'],
                            wall['position']['x'],
                            wall['position']['y'],
                            wall['position']['z']
                        ])
                
                # Windows section
                writer.writerow([])
                writer.writerow(['WINDOWS'])
                writer.writerow([])
                writer.writerow(['Building Part', 'Window Name', 'Width (m)', 'Height (m)', 
                               'Area (m²)', 'Position X', 'Position Y', 'Position Z'])
                
                for building_name, data in self.building_parts.items():
                    for window in data['windows']:
                        writer.writerow([
                            building_name,
                            window['name'],
                            window['width'],
                            window['height'],
                            window['area'],
                            window['position']['x'],
                            window['position']['y'],
                            window['position']['z']
                        ])
                
                # Doors section
                writer.writerow([])
                writer.writerow(['DOORS'])
                writer.writerow([])
                writer.writerow(['Building Part', 'Door Name', 'Width (m)', 'Height (m)', 
                               'Area (m²)', 'Position X', 'Position Y', 'Position Z'])
                
                for building_name, data in self.building_parts.items():
                    for door in data['doors']:
                        writer.writerow([
                            building_name,
                            door['name'],
                            door['width'],
                            door['height'],
                            door['area'],
                            door['position']['x'],
                            door['position']['y'],
                            door['position']['z']
                        ])
            
            print(f"\nData exported to: {output_file}")
            return True
        
        except Exception as e:
            print(f"Error exporting CSV: {e}")
            return False


def main():
    """Main function"""
    usdz_file = "room.usdz"
    output_csv = "room_analysis.csv"
    
    if not os.path.exists(usdz_file):
        print(f"Error: {usdz_file} not found")
        return
    
    print(f"Processing: {usdz_file}")
    print("="*80)
    
    # Analyze building
    analyzer = BuildingAnalyzer(usdz_file)
    
    if analyzer.extract_data():
        analyzer.export_to_csv(output_csv)
        print("\nAnalysis complete!")
    else:
        print("Analysis failed!")


if __name__ == "__main__":
    main()
