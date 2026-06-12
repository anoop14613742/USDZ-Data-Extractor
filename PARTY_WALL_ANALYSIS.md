#!/usr/bin/env python3
"""
Party Wall Detection Analysis
Explores different methods to identify party walls (shared with neighbors)
from USDZ/LiDAR scan data
"""

# ============================================================================
# CHALLENGE: Identifying Party Walls
# ============================================================================
#
# Party walls are walls shared with neighboring properties (different owners)
# They appear in the scan only as HALF the wall (your side)
# Problem: Scan data alone cannot distinguish:
#   - Interior walls (fully scanned on both sides)
#   - Party walls (only scanned on one side)
#
# ============================================================================

"""
ANALYSIS OF DETECTION METHODS
"""

# METHOD 1: Wall Thickness Analysis
# ============================================================================
# Concept: Party walls are typically thicker (100-150mm)
#         Interior walls might be thinner (100mm)
#         Exterior walls vary
#
# Limitations:
#   ❌ Wall thickness shows in scan as 0.20m (seems to be LiDAR point cloud width)
#   ❌ Not actual structural thickness from the data
#   ❌ Unreliable for differentiation
#
# Likelihood of working: ⭐☆☆ (Very Low)

print("""
METHOD 1: Wall Thickness Analysis
- Current data shows wall depth: 0.20m (likely LiDAR resolution)
- Cannot reliably determine party vs exterior vs interior from thickness
- Not recommended as primary method
""")


# METHOD 2: Material/Surface Analysis
# ============================================================================
# Concept: Party walls may have different materials/finishes
#         Scans might capture different paint/surface on party walls
#
# What's available in USDZ:
#   - Material IDs (Material_0, Material_1, etc.)
#   - Surface properties (if present)
#   - Color information
#
# Limitations:
#   ❌ Depends on LiDAR capturing color (may not)
#   ❌ Paint color doesn't reliably indicate party walls
#   ❌ Different scanning conditions affect appearance
#
# Likelihood of working: ⭐⭐☆ (Low-Medium)

print("""
METHOD 2: Material/Surface Analysis
- Extract material IDs from walls
- Look for pattern differences
- Problem: LiDAR scans may not have accurate color data
- Not reliable without additional metadata
""")


# METHOD 3: Wall Connectivity Analysis
# ============================================================================
# Concept: Party walls have geometry ONLY on one side (your property side)
#         Interior walls have geometry on both sides
#         Exterior walls have specific edge patterns
#
# Detection:
#   - Analyze mesh vertices
#   - Party wall: Only vertices on interior side
#   - Interior wall: Vertices surrounding completely
#   - Exterior wall: Open edges matching building boundary
#
# Requires: Mesh vertex data analysis
#
# Limitations:
#   ⚠️  Very complex analysis
#   ⚠️  May not work with decimated/simplified meshes
#   ❓ Depends on quality of scan mesh
#
# Likelihood of working: ⭐⭐⭐ (Medium-High if mesh is detailed)

print("""
METHOD 3: Mesh Vertex Analysis
- Parse mesh vertices for each wall
- Party wall: Vertices only on interior (one-sided geometry)
- Interior wall: Vertices on both sides (two-sided geometry)
- Exterior wall: Open edges at building perimeter

Requires: Detailed mesh analysis
Feasibility: High if LiDAR mesh is well-structured
""")


# METHOD 4: Normal Vector Analysis
# ============================================================================
# Concept: Wall normals point OUTWARD for all walls
#         But party walls typically face inward (one-sided)
#         Interior walls have normals in both directions
#
# Detection:
#   - Calculate wall normal vectors
#   - Party wall: Single normal direction (one-sided)
#   - Interior wall: Normals on both sides
#   - Exterior wall: Normal points outward
#
# Likelihood of working: ⭐⭐⭐⭐ (Medium-High)

print("""
METHOD 4: Normal Vector Analysis
- Calculate surface normals for each wall
- One-sided normal = Party wall
- Two-sided normals = Interior wall
- Outward normal at perimeter = Exterior wall

Complexity: Medium
Reliability: Good (if mesh data is complete)
""")


# METHOD 5: Edge Detection & Boundary Analysis
# ============================================================================
# Concept: Party walls have hard edges (abrupt boundary)
#         Interior walls have soft edges (connect to other walls)
#         Exterior walls continue to building edge
#
# Detection:
#   - Analyze edges at wall boundaries
#   - Party wall: Sharp edge, faces only inward
#   - Interior wall: Connected to other walls
#   - Exterior wall: Aligns with building perimeter
#
# Likelihood of working: ⭐⭐⭐ (Medium)

print("""
METHOD 5: Edge & Boundary Analysis
- Check if wall edges are connected or isolated
- Party wall: One-sided, hard edges
- Interior wall: Multiple connections
- Exterior wall: At building boundary

Complexity: Medium
Reliability: Medium (depends on edge data quality)
""")


# METHOD 6: User Annotation/Configuration
# ============================================================================
# Concept: User manually marks which walls are party walls
#
# Implementation:
#   - GUI shows all external walls
#   - User clicks to mark party walls
#   - Script applies marking to CSV
#   - Could save configuration for reuse
#
# Likelihood of working: ⭐⭐⭐⭐⭐ (Very High - Manual)

print("""
METHOD 6: User Annotation (Recommended)
- Display all external walls in GUI
- User selects which are party walls
- System tags them accordingly
- Save configuration for reuse

Advantage: Accurate
Disadvantage: Manual effort
Best for: When scan data alone insufficient
""")


# METHOD 7: Position-Based Heuristic
# ============================================================================
# Concept: In typical housing layouts:
#   - Front/back walls often external
#   - Side walls often party (shared with neighbors)
#   - Walls at specific coordinates likely party
#
# Detection:
#   - If wall on left/right edge of building = likely party
#   - If wall on front/back = likely external/facade
#   - Compare with typical UK semi-detached/terrace patterns
#
# Limitations:
#   ⚠️  Very assumptions-based
#   ⚠️  Different building types have different patterns
#   ⚠️  Doesn't work for detached/standalone buildings
#
# Likelihood of working: ⭐⭐☆ (Low-Medium, Building-Specific)

print("""
METHOD 7: Position-Based Heuristic
- Side walls (left/right) = likely party walls
- Front/back walls = likely external
- Based on typical building layouts

Limitations: Assumes standard building layout
Not reliable for unusual designs
""")


# METHOD 8: Depth/Shadow Analysis
# ============================================================================
# Concept: LiDAR scans show different point cloud density:
#   - Party walls: Light, limited penetration (scan from one side)
#   - Exterior walls: Medium, standard point density
#   - Interior walls: Heavy, multiple scan passes
#
# Detection:
#   - Analyze point cloud density behind wall
#   - Low density = Party wall (reflects limited scanning)
#   - High density = Interior wall (multiple access points)
#
# Requires: Access to raw point cloud data
#
# Likelihood of working: ⭐⭐⭐ (Medium)

print("""
METHOD 8: Point Cloud Density Analysis
- Analyze LiDAR point density per wall
- Party wall: Lower density (one-sided scan)
- Interior wall: Higher density (multiple scan angles)

Requires: Raw point cloud access (may not be in USDZ)
Complexity: High
""")

# ============================================================================
# RECOMMENDATION
# ============================================================================

print("""
================================================================================
RECOMMENDED APPROACH - HYBRID SOLUTION
================================================================================

Best approach: Combination of Automatic Detection + User Confirmation

STEP 1: Automatic Detection
--------
1. Mesh Connectivity Analysis (Method 3 or 4)
   - Analyze wall mesh geometry
   - Identify one-sided walls (likely party walls)
   - Create initial classification

2. Position-Based Heuristic (Method 7)
   - Walls at left/right edges = candidate party walls
   - Use as secondary check

3. Result: Preliminary list of party wall candidates

STEP 2: User Confirmation (GUI)
--------
1. Display all candidate party walls
2. User confirms/rejects each suggestion
3. User can manually add additional party walls
4. Save configuration for reuse

STEP 3: Final Classification
--------
- Confirmed party walls = tagged as "party"
- Rejected candidates = tagged as "external"
- Manually added = tagged as "party"
- All others = tagged as "external"

================================================================================
IMMEDIATE SOLUTION - Add Party Wall UI
================================================================================

For now, I recommend adding a simple feature to the GUI:

1. Extract all external walls (current method)
2. In GUI, show list of external walls
3. Add checkboxes: "Is this a party wall?"
4. User marks which ones are party walls
5. CSV export includes user-marked walls

This can be implemented in 30 minutes and is 100% accurate.

Example UI:
  ┌─────────────────────────────────────────┐
  │ External Walls - Mark Party Walls       │
  ├─────────────────────────────────────────┤
  │ ☐ wall_001 (Length: 3.91m)              │
  │ ☑ wall_002 (Length: 1.70m) ← Party wall │
  │ ☐ wall_003 (Length: 2.35m)              │
  │ ☐ wall_004 (Length: 4.59m)              │
  │ ☑ wall_005 (Length: 1.66m) ← Party wall │
  └─────────────────────────────────────────┘

================================================================================
ADVANCED SOLUTIONS - More Effort, More Accuracy
================================================================================

If you want automatic detection (no manual work):

Option A: Mesh Connectivity Analysis (Medium Complexity)
- Analyze wall mesh vertices
- Detect one-sided vs two-sided geometry
- Classify automatically
- Time to implement: 2-3 hours
- Accuracy: 70-85%

Option B: Normal Vector Analysis (Medium-High Complexity)
- Calculate wall normal vectors
- Detect one-sided vs two-sided normals
- Classify automatically
- Time to implement: 2-3 hours
- Accuracy: 75-90%

Option C: Machine Learning (High Complexity)
- Train on known party walls
- Predict based on geometry patterns
- Very high accuracy
- Time to implement: 6-8 hours
- Accuracy: 85-95%

================================================================================
MY RECOMMENDATION FOR YOU
================================================================================

START WITH: User Annotation Method (Method 6)

Why?
✅ 100% accurate (user knows their building)
✅ Quick to implement (30 minutes)
✅ No complex mesh analysis needed
✅ Works with any building layout
✅ User can correct if needed
✅ Can save configurations for future files

THEN IF NEEDED: Add Automatic Detection

Later you could add automatic detection using:
- Mesh connectivity analysis
- Position heuristics
- User confirmation overlay

This gives best of both worlds:
- Fast automatic detection (80% accuracy)
- User confirmation (100% final accuracy)

================================================================================
""")

# Example structure for User Annotation approach:

class PartyWallDetectionUI:
    """
    User annotation approach for party wall identification
    """
    
    @staticmethod
    def add_party_wall_selector_to_gui():
        """
        What to add to the Master GUI:
        
        1. After extraction completes, show new dialog:
           "Mark Party Walls"
           
        2. Display list of all external walls:
           ☐ Wall 1 - Length: 3.91m - External wall on north
           ☐ Wall 2 - Length: 1.70m - External wall on east
           ☐ Wall 3 - Length: 2.35m - External wall on south
           
        3. User clicks checkboxes to mark party walls:
           ☑ Wall 2 - Length: 1.70m - External wall on east (PARTY WALL)
           
        4. When user clicks "Done":
           - Update wall classifications
           - Export new CSV with party wall data
        """
        pass
    
    @staticmethod
    def save_party_wall_config():
        """
        Save user's party wall selections for this building
        
        Config file: building_name_party_walls.json
        {
            "building": "Main",
            "party_walls": ["wall_001", "wall_003"],
            "notes": "Side walls shared with neighbors"
        }
        
        Allows reuse if scanning the same building again
        """
        pass
    
    @staticmethod
    def import_party_wall_config():
        """
        Load previously saved party wall config
        Automatic application without user re-selection
        """
        pass

# ============================================================================
# IMPLEMENTATION RECOMMENDATION
# ============================================================================

print("""
IMPLEMENTATION PLAN
===================

Option 1: QUICK (1-2 hours)
---------------------------
1. Modify extract_master_gui.py
2. Add "Party Walls" step to GUI workflow
3. After extraction, show dialog with all external walls
4. User selects which are party walls
5. Update CSV with party wall flags
6. Done!

Option 2: MEDIUM (3-4 hours)
----------------------------
1. Implement Option 1
2. Add "Save Configuration" feature
3. Add "Load Configuration" feature
4. Add mesh connectivity analysis (basic)
5. Show suggestions for automatic detection
6. User confirms suggestions

Option 3: FULL (5-6 hours)
--------------------------
1. Implement Options 1 & 2
2. Add advanced mesh analysis (Methods 3-5)
3. Implement position-based heuristics
4. Machine learning trainer (optional)
5. Full automatic detection with user override

Which would you prefer?
""")
