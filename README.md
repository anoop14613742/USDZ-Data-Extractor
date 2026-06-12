# USDZ Data Extractor

USDZ Data Extractor is a small Python toolkit for reading USDZ room scans and exporting useful building measurements to CSV. It can extract windows, doors, walls, floor elements, dimensions, approximate positions, areas, and a basic wall classification for building analysis.

## Features

- Extract window, door, wall, and floor geometry from USDZ files.
- Calculate width, height, depth, position, and area from USD bounding boxes.
- Estimate window facing direction from scene position.
- Export clean CSV files for spreadsheet or CAD review workflows.
- Use either a graphical interface or command-line scripts.
- Run advanced wall analysis to classify external and party walls with heuristic rules.

## Project Files

| File | Purpose |
| --- | --- |
| `extract_master_gui.py` | Recommended GUI with basic and advanced analysis modes. |
| `extract_usdz_data.py` | Basic command-line extractor for windows, doors, walls, and floors. |
| `extract_building_analysis.py` | Advanced command-line building analysis and wall classification. |
| `extract_usdz_data_gui.py` | Simpler GUI for basic extraction. |
| `analyze_usdz_structure.py` | Debug utility for printing the USDZ scene hierarchy. |
| `room.usdz` | Sample input file. |
| `room_data.csv` | Sample basic extraction output. |
| `room_analysis.csv` | Sample advanced analysis output. |
| `QUICKSTART.md` | Short usage guide. |
| `INDEX.md` | Full project index. |
| `REQUIREMENTS_DELIVERY.md` | Requirement-to-feature delivery summary. |
| `REQUIREMENTS_ANALYSIS.md` | Notes on assumptions, limits, and analysis approach. |

## Requirements

- Python 3.8 or newer
- Pixar USD Python bindings from `usd-core`
- Tkinter for the GUI scripts. Tkinter is included with most standard Python installers on Windows.

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

If you prefer installing manually:

```bash
python -m pip install usd-core
```

## Quick Start

Run the recommended GUI:

```bash
python extract_master_gui.py
```

Then:

1. Select a `.usdz` file.
2. Select an output folder.
3. Choose Advanced or Basic mode.
4. Click Extract Data.
5. Open the generated CSV from the output folder.

## Command-Line Usage

Basic extraction:

```bash
python extract_usdz_data.py room.usdz --output room_data.csv
```

Advanced building analysis:

```bash
python extract_building_analysis.py
```

Inspect the USDZ scene structure:

```bash
python analyze_usdz_structure.py
```

Show all options for the basic extractor:

```bash
python extract_usdz_data.py --help
```

## CSV Output

The basic extractor writes these columns:

| Column | Description |
| --- | --- |
| `Data Type` | Element category: Window, Door, Wall, or Floor. |
| `Name` | USD scene path or object identifier. |
| `Width (m)` | X-axis bounding-box size. |
| `Height (m)` | Z-axis bounding-box size. |
| `Depth (m)` | Y-axis bounding-box size. |
| `Position X` | Minimum X coordinate. |
| `Position Y` | Minimum Y coordinate. |
| `Position Z` | Minimum Z coordinate. |
| `Facing Direction` | Estimated cardinal direction for windows. |
| `Area (m2)` | Width multiplied by height. |

Example:

```csv
Data Type,Name,Width (m),Height (m),Depth (m),Position X,Position Y,Position Z,Facing Direction,Area (m2)
Window,/room/Geom/Node/window_30D54A92,1.137,0.2,1.181,-0.569,-0.591,-0.1,South,0.227
Door,/room/Geom/Node/door_isOpen_false,0.834,0.218,0.109,-0.417,-1.016,-0.109,N/A,0.182
Wall,/room/Geom/Node/wall_3BF99603,1.812,0.2,2.369,,,,N/A,0.362
```

## How It Works

The extractor opens the USDZ file with Pixar USD, traverses the scene graph, computes world-space bounding boxes for primitives, classifies primitives by object names such as `window`, `door`, `wall`, and `floor`, then exports the measurements to CSV.

The advanced analyzer groups walls by spatial proximity and marks walls near each building group's outer bounds as external. Walls inside those bounds are treated as party or internal walls. This is a practical heuristic, not a legal or structural survey.

## Accuracy Notes

- Measurements depend on the scale and quality of the USDZ scan.
- Wall height may represent scan geometry thickness or a bounding-box dimension rather than true construction height.
- Facing direction is position-based and should be verified in a 3D viewer for production decisions.
- Party wall detection is heuristic. Confirm important results with CAD, BIM, or manual review.

## Troubleshooting

### `USD libraries not installed`

Install the dependency:

```bash
python -m pip install usd-core
```

### `File not found`

Pass the USDZ path explicitly:

```bash
python extract_usdz_data.py "C:\path\to\your_file.usdz" --output output.csv
```

### No windows or doors detected

The extractor classifies objects from names in the USD scene. Use:

```bash
python analyze_usdz_structure.py
```

Then check whether objects contain names such as `window`, `door`, `wall`, or `floor`.

## License

This project is provided as-is for USDZ data extraction and analysis.
