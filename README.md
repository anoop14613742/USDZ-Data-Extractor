# USDZ Data Extractor

A Python script that automatically extracts geometric data from USDZ (Universal Scene Description) files, including window dimensions, door measurements, wall sizes, and spatial positioning.

## Features

- ✅ Extract window dimensions (height, width, depth)
- ✅ Identify window facing direction (North, South, East, West)
- ✅ Extract door dimensions and positions
- ✅ Measure wall dimensions and areas
- ✅ Calculate floor/storey heights
- ✅ Compute areas and perimeters
- ✅ Export all data to CSV format for easy analysis

## Requirements

- Python 3.7 or higher
- `usd-core` library

## Installation

### 1. Install Python
Ensure Python 3.7+ is installed on your system. [Download Python](https://www.python.org/downloads/)

### 2. Install Required Library

```bash
pip install usd-core
```

Or install directly from the script directory:

```bash
cd path/to/alfred100
pip install usd-core
```

## Usage

### Basic Usage

```bash
python extract_usdz_data.py
```

The script will:
1. Look for `room.usdz` in the current directory
2. Process the file and extract all geometric data
3. Generate `room_data.csv` with the extracted information

### Processing Multiple Files

Edit the `main()` function in the script to process different USDZ files:

```python
def main():
    usdz_file = "your_file.usdz"  # Change this to your file
    output_csv = "your_output.csv"  # Change output name
```

Then run:
```bash
python extract_usdz_data.py
```

## How the Script Works

### 1. **File Opening**
The script opens the USDZ file using the Pixar USD library and loads it as a stage (scene graph).

```python
stage = Usd.Stage.Open(usdz_file_path)
```

### 2. **Scene Graph Traversal**
The script recursively traverses all primitives (objects) in the 3D scene:
- Identifies objects by their names and types
- Extracts bounding boxes for each object
- Classifies objects as windows, doors, walls, or floors

### 3. **Dimension Extraction**
For each object, the script calculates:
- **Width**: Distance along the X-axis (left-right)
- **Height**: Distance along the Z-axis (up-down)
- **Depth**: Distance along the Y-axis (front-back)
- **Position**: X, Y, Z coordinates in the scene
- **Area**: Width × Height (useful for windows and doors)

### 4. **Direction Detection**
The script estimates window facing directions based on their position in the room:
- **East/West**: Determined by X-coordinate (if X > 0 = East, X < 0 = West)
- **North/South**: Determined by Y-coordinate (if Y > 0 = North, Y < 0 = South)

### 5. **CSV Export**
All extracted data is formatted and exported to a CSV file with the following columns:

| Column | Description |
|--------|-------------|
| Data Type | Object classification (Window, Door, Wall) |
| Name | Internal object identifier |
| Width (m) | Width measurement in meters |
| Height (m) | Height measurement in meters |
| Depth (m) | Depth measurement in meters |
| Position X | X-coordinate in 3D space |
| Position Y | Y-coordinate in 3D space |
| Position Z | Z-coordinate in 3D space |
| Facing Direction | Cardinal direction (North/South/East/West) |
| Area (m²) | Calculated area (Width × Height) |

## Output Example

```csv
Data Type,Name,Width (m),Height (m),Depth (m),Position X,Position Y,Position Z,Facing Direction,Area (m²)
Window,window_30D54A92_7736_413F_AB43_468B314B0FCA,1.137,0.2,1.181,-0.569,-0.591,-0.1,South,0.227
Window,window_8FE71E2B_88AD_481B_8CBD_559D210B1B72,0.882,0.2,1.055,-0.441,-0.528,-0.1,South,0.176
Door,door_isOpen__false__E8D2AA75_9505_4B61_A7F4_6F1EF1BCDAAB,0.834,0.218,,-0.417,-1.016,-0.109,N/A,0.182
Wall,wall_3BF99603_7002_4EE6_BA74_20BE18026D00,1.812,0.2,2.369,,,,N/A,0.362
```

## Script Functions

### `extract_usdz_data(usdz_file_path)`
**Purpose**: Main function that opens and processes the USDZ file

**Parameters**:
- `usdz_file_path` (str): Path to the USDZ file

**Returns**: Dictionary containing:
- `windows`: List of window data
- `doors`: List of door data
- `walls`: List of wall data
- `floor_height`: Calculated floor height
- `room_dimensions`: Overall room measurements
- `metadata`: Additional file information

### `traverse_prim(prim, extracted_data, depth=0)`
**Purpose**: Recursively traverses the USD scene graph

**Parameters**:
- `prim`: USD primitive object
- `extracted_data`: Data dictionary to populate
- `depth`: Current traversal depth level

**Description**: 
- Analyzes each primitive in the scene
- Calculates bounding boxes for geometry
- Classifies objects based on naming conventions
- Stores measurements and positions

### `extract_window_facing_direction(window_data, stage_data)`
**Purpose**: Determines window facing direction

**Parameters**:
- `window_data`: Window data dictionary
- `stage_data`: Overall stage data

**Returns**: String (North/South/East/West)

**Logic**:
- Compares X and Y coordinates to room center
- Returns cardinal direction based on position

### `export_to_csv(extracted_data, output_file)`
**Purpose**: Exports extracted data to CSV file

**Parameters**:
- `extracted_data`: Dictionary of extracted data
- `output_file`: Output CSV file path

**Description**:
- Creates CSV file with headers
- Writes window, door, and wall data
- Calculates areas for each object
- Formats all measurements consistently

### `main()`
**Purpose**: Entry point for script execution

**Default Behavior**:
- Processes `room.usdz` from current directory
- Generates `room_data.csv` output
- Prints extraction summary to console

## Example Output

When you run the script, you'll see console output similar to:

```
Processing: room.usdz
--------------------------------------------------
Successfully opened: room.usdz
Root layer: D:\alfred100\room.usdz
Found window: /room/Geom/Node_0/Node_1/Node_2/window_30D54A92_7736_413F_AB43_468B314B0FCA - W:1.14 H:0.20
Found window: /room/Geom/Node_0/Node_1/Node_2/window_8FE71E2B_88AD_481B_8CBD_559D210B1B72 - W:0.88 H:0.20
Found door: /room/Geom/Node_0/Node_1/Node_2/door_isOpen__false__E8D2AA75_9505_4B61_A7F4_6F1EF1BCDAAB - W:0.83 H:0.22

==================================================
EXTRACTION SUMMARY
==================================================
Windows found: 2
Doors found: 3
Walls found: 11

Window Details:
  Window 1: Width=1.137, Height=0.2, Area=0.23m², Facing=South
  Window 2: Width=0.882, Height=0.2, Area=0.18m², Facing=South

Data exported to: room_data.csv

Extraction complete!
```

## Troubleshooting

### Issue: "USD libraries not installed"
**Solution**: Install the USD library
```bash
pip install usd-core
```

### Issue: File not found error
**Solution**: Ensure the USDZ file is in the same directory as the script, or provide the full path:
```python
usdz_file = "C:/full/path/to/your/file.usdz"
```

### Issue: No windows/doors detected
**Possible causes**:
- Objects not named with "window" or "door" keywords
- Objects are grouped under different parent nodes
- File may need processing in 3D application first

**Solution**: Check object naming in Blender or other 3D viewer before processing

### Issue: Inaccurate facing directions
**Note**: Current facing direction detection is basic (position-based). For more accuracy:
- Manually verify directions in Blender or other 3D viewer
- Consider enhancing with normal vector calculations

## Advanced Customization

### Modify Object Classification
Edit the `traverse_prim()` function to add custom classifications:

```python
if 'custom_object' in prim_name:
    extracted_data['custom_objects'].append({...})
```

### Change Unit System
Modify the script to convert measurements to different units (currently in meters):

```python
# Convert to feet (multiply by 3.28084)
width_feet = width * 3.28084
```

### Add Custom Attributes
Extract additional object attributes like materials, colors, or custom properties:

```python
attributes = prim.GetAttributes()
for attr in attributes:
    print(f"{attr.GetName()}: {attr.Get()}")
```

## File Structure

```
alfred100/
├── extract_usdz_data.py      # Main script
├── room.usdz                  # Input USDZ file
├── room_data.csv              # Generated output
└── README.md                  # This file
```

## License

This script is provided as-is for data extraction from USDZ files.

## Support

For issues or questions:
1. Check the Troubleshooting section above
2. Verify your USDZ file structure in Blender or another viewer
3. Ensure all dependencies are installed correctly

---

**Created**: November 21, 2025  
**Version**: 1.0  
**Compatible with**: Python 3.7+
#   U S D Z - D a t a - E x t r a c t o r  
 