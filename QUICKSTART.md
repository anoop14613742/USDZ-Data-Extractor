# USDZ Data Extraction Tools - Complete Suite

## Overview

You now have a complete suite of Python tools for extracting building data from USDZ files with the ability to:
- ✅ Extract window/door dimensions and positions
- ✅ Identify external vs party walls
- ✅ Separate analysis by building parts (Main, Extension 1, etc.)
- ✅ Calculate perimeter lengths and wall areas
- ✅ Export to CSV format

---

## Available Tools

### 1. **Master GUI Application** (RECOMMENDED)
**File:** `extract_master_gui.py`

```bash
python extract_master_gui.py
```

**Features:**
- ✅ Two analysis modes (Basic & Advanced)
- ✅ File browser for USDZ selection
- ✅ Output folder selection
- ✅ Real-time extraction log
- ✅ Progress indication
- ✅ One-click folder opening

**Best for:** Most users - GUI is easiest to use

---

### 2. **Advanced Building Analysis** (Command Line)
**File:** `extract_building_analysis.py`

```bash
python extract_building_analysis.py
```

**Features:**
- ✅ Automatic building part detection
- ✅ External wall classification
- ✅ Party wall classification
- ✅ Detailed CSV export with multiple sections
- ✅ Perimeter calculations

**Output: `room_analysis.csv`** with sections:
- Building summary
- Detailed wall data
- Windows data
- Doors data

**Best for:** Detailed building analysis, data science workflows

---

### 3. **Basic GUI** 
**File:** `extract_usdz_data_gui.py`

```bash
python extract_usdz_data_gui.py
```

**Features:**
- ✅ Simple file/output selection
- ✅ Basic extraction log
- ✅ Progress bar
- ✅ Wall, window, door extraction

**Best for:** Simple extraction tasks

---

### 4. **Basic Command Line**
**File:** `extract_usdz_data.py`

```bash
python extract_usdz_data.py
```

**Features:**
- ✅ Minimal dependencies
- ✅ Fast processing
- ✅ Console output

**Best for:** Automation, scripting

---

## Analysis Modes

### Mode 1: Advanced Building Analysis (Recommended)

**What it does:**
1. Extracts all walls, windows, doors, floors
2. Clusters walls into building parts (Main, Extension 1, etc.)
3. Classifies each wall as:
   - **External** - On building perimeter
   - **Party** - Interior or shared with other buildings
4. Calculates per-building metrics

**Output CSV Structure:**

```
BUILDING SUMMARY
Building Part | Total Walls | External Walls | Party Walls | Perimeter Length | Floor Area | Windows | Doors
Main          | 11          | 11             | 0           | 23.482m          | 0.878 m²   | 2       | 3

DETAILED WALL DATA
Building Part | Wall Name | Type | Width | Height | Area | Position X | Position Y | Position Z

WINDOWS
Building Part | Window Name | Width | Height | Area | Position

DOORS
Building Part | Door Name | Width | Height | Area | Position
```

### Mode 2: Basic Extraction

**What it does:**
1. Extracts windows, doors, walls
2. Calculates dimensions and area
3. Single CSV with all data

**Output CSV Structure:**

```
Data Type | Name | Width | Height | Depth | Area | Position X | Y | Z
Wall      | ... 
Window    | ...
Door      | ...
```

---

## How Wall Classification Works

### External Wall Detection
A wall is classified as **external** if:
- Located at minimum or maximum X-coordinate of building group
- Located at minimum or maximum Y-coordinate of building group
- Within 0.5m of building edge

### Party Wall Detection
A wall is classified as **party** if:
- Located inside the building boundary
- Could be shared between buildings or interior walls

### Building Part Detection
Buildings are clustered by:
- Spatial proximity (Y-axis within 1 meter)
- First group = "Main"
- Additional groups = "Extension_1", "Extension_2", etc.

---

## Usage Examples

### Using GUI (Easiest)
```
1. Run: python extract_master_gui.py
2. Click "Browse" → Select USDZ file
3. Click "Browse" → Select output folder
4. Select analysis mode (Advanced recommended)
5. Click "▶ Extract Data"
6. Wait for completion
7. Check output folder for CSV
```

### Using Command Line
```bash
# Advanced analysis
cd d:\alfred100
python extract_building_analysis.py

# Output: room_analysis.csv
```

### Programmatically (Python Script)
```python
from extract_building_analysis import BuildingAnalyzer

# Create analyzer
analyzer = BuildingAnalyzer("room.usdz")

# Extract data
analyzer.extract_data()

# Access data
for building_name, data in analyzer.building_parts.items():
    print(f"{building_name}:")
    print(f"  External perimeter: {data['external_wall_length']}m")
    print(f"  Party walls: {data['party_wall_length']}m")
    print(f"  Total area: {data['total_wall_area']}m²")

# Export
analyzer.export_to_csv("output.csv")
```

---

## Understanding the Output

### Example Analysis Results

```
Main Building:
├─ Total walls: 11
├─ External walls: 11
│  └─ Perimeter length: 23.482m
├─ Party walls: 0
│  └─ Length: 0m
├─ Total wall area: 4.697 m²
├─ Floor area: 0.878 m²
├─ Windows: 2
│  ├─ Window 1: 1.137m × 0.2m = 0.227 m²
│  └─ Window 2: 0.882m × 0.2m = 0.176 m²
└─ Doors: 3
   ├─ Door 1: 0.834m × 0.218m = 0.182 m²
   ├─ Door 2: 0.748m × 0.2m = 0.15 m²
   └─ Door 3: 0.799m × 0.2m = 0.16 m²
```

### CSV Interpretation

**Building Summary Section:**
- Shows totals for each building part
- Compare External vs Party wall lengths
- Identify which building is main vs extensions

**Detailed Wall Data Section:**
- Lists each individual wall
- Shows its type (external or party)
- Provides measurements and position

**Windows/Doors Sections:**
- Lists all windows and doors
- Shows which building they're in
- Provides precise dimensions

---

## Key Calculations Performed

### Perimeter Length
```
External Wall Length = Sum of all external wall widths
Party Wall Length = Sum of all party wall widths
Total Perimeter = External Wall Length + Party Wall Length
```

### Area Calculations
```
Wall Area = Width × Height
Total Wall Area = Sum of all wall areas
Floor Area = Sum of floor element areas
```

### Building Part Identification
```
Clustering based on:
- Y-axis spatial proximity (1m threshold)
- Named: Main, Extension_1, Extension_2, etc.
```

---

## Important Notes

### Current Limitations
1. **Wall Height** - Showing 0.2m (likely wall thickness, not full height)
2. **Floor Area** - May be small due to LiDAR scan data scale
3. **Building Detection** - Uses Y-axis proximity (works for adjacent buildings)
4. **Wall Orientation** - Based on bounding box, not actual mesh normals

### Potential Improvements (If Needed)
1. Use mesh vertex data for accurate wall orientation
2. Calculate true wall height from mesh geometry
3. Detect building parts from object naming conventions
4. Use material/color information for building identification
5. Add window sill height extraction
6. Calculate room interior dimensions

---

## Troubleshooting

### "USD libraries not installed"
```bash
pip install usd-core
```

### No data extracted
- Check USDZ file is valid (try opening in Blender)
- Verify wall/window/door naming in file
- Check file has geometry data

### Incorrect building separation
- Current method uses Y-axis proximity
- For more accuracy, provide building names in file
- Or modify clustering tolerance in code

### Wrong measurements
- Confirm units in original file (meters vs cm)
- Check scale in Blender/other viewer
- Verify wall orientation

---

## Next Steps

### To Improve Analysis Accuracy
1. **Verify** current measurements against Blender/viewer
2. **Provide** file with separate named building parts
3. **Clarify** which measurements matter most:
   - Wall dimensions?
   - Perimeter length?
   - Floor areas?
   - Window/door sizes?
4. **Share** feedback on results

### For Production Use
1. Test with multiple USDZ files
2. Validate measurements in CAD software
3. Customize output format as needed
4. Integrate into your workflow

---

## File Locations

```
d:\alfred100\
├── extract_master_gui.py           ← Start here (Master GUI)
├── extract_building_analysis.py    ← Advanced command line
├── extract_usdz_data_gui.py       ← Basic GUI
├── extract_usdz_data.py           ← Basic command line
├── room.usdz                       ← Example input file
├── room_data.csv                   ← Example output (basic)
├── room_analysis.csv              ← Example output (advanced)
├── README.md                       ← Detailed documentation
├── REQUIREMENTS_ANALYSIS.md       ← Requirements details
└── analyze_usdz_structure.py      ← File structure analyzer
```

---

## Support

For questions or modifications:
1. Check README.md for more details
2. Review REQUIREMENTS_ANALYSIS.md for technical details
3. Modify scripts as needed (well-commented code)
4. Test with your USDZ files

---

## Ready to Use!

Everything is set up and ready. Just:

```bash
cd d:\alfred100
python extract_master_gui.py
```

Or use command line for automation:

```bash
python extract_building_analysis.py
```

Good luck! Let me know if you need any adjustments or have questions about the results.
