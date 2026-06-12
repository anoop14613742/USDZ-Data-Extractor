#!/usr/bin/env python3
"""
Analyze USDZ file structure to understand building parts and wall organization
"""

import os
try:
    import pxr.Usd as Usd
    import pxr.UsdGeom as UsdGeom
except ImportError:
    print("Error: USD libraries not installed. Install with: pip install usd-core")
    exit(1)


def analyze_usdz_structure(usdz_file_path):
    """Analyze and print the structure of USDZ file"""
    
    try:
        stage = Usd.Stage.Open(usdz_file_path)
        
        if not stage:
            print(f"Error: Could not open {usdz_file_path}")
            return
        
        print(f"Successfully opened: {usdz_file_path}")
        print("=" * 80)
        print("\nUSDAZ STRUCTURE ANALYSIS")
        print("=" * 80)
        
        # Traverse and print structure
        traverse_and_print(stage.GetPseudoRoot(), level=0)
        
    except Exception as e:
        print(f"Error: {e}")


def traverse_and_print(prim, level=0):
    """Recursively traverse and print primitives"""
    
    indent = "  " * level
    prim_path = str(prim.GetPath())
    prim_type = prim.GetTypeName()
    prim_name = prim.GetName()
    
    # Get bounds info
    try:
        bbox_cache = UsdGeom.BBoxCache(Usd.TimeCode.Default(), ["default"])
        bounds = bbox_cache.ComputeWorldBound(prim)
        range_obj = bounds.GetRange()
        
        if not range_obj.IsEmpty():
            min_pt = range_obj.GetMin()
            max_pt = range_obj.GetMax()
            width = abs(max_pt[0] - min_pt[0])
            height = abs(max_pt[2] - min_pt[2])
            depth = abs(max_pt[1] - min_pt[1])
            
            bounds_info = f" [W:{width:.2f}, H:{height:.2f}, D:{depth:.2f}]"
        else:
            bounds_info = ""
    except:
        bounds_info = ""
    
    # Print prim info
    print(f"{indent}├─ {prim_name} ({prim_type}){bounds_info}")
    
    # Recursively print children
    for child in prim.GetChildren():
        traverse_and_print(child, level + 1)


def main():
    """Main function"""
    usdz_file = "room.usdz"
    
    if not os.path.exists(usdz_file):
        print(f"Error: {usdz_file} not found")
        return
    
    analyze_usdz_structure(usdz_file)


if __name__ == "__main__":
    main()
