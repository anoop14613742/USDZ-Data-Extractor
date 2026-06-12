# Requirements Delivery

This file maps the requested USDZ extraction goals to the files included in this repository.

| Requirement | Status | Implementation |
| --- | --- | --- |
| Extract window dimensions | Delivered | `extract_usdz_data.py`, `extract_usdz_data_gui.py`, `extract_master_gui.py` |
| Extract door dimensions | Delivered | `extract_usdz_data.py`, `extract_usdz_data_gui.py`, `extract_master_gui.py` |
| Extract wall measurements | Delivered | All extractor scripts |
| Export data to CSV | Delivered | Basic and advanced CSV exporters |
| Provide GUI workflow | Delivered | `extract_master_gui.py` and `extract_usdz_data_gui.py` |
| Provide command-line workflow | Delivered | `extract_usdz_data.py` and `extract_building_analysis.py` |
| Identify external walls | Delivered with heuristic | `extract_building_analysis.py`, advanced mode in `extract_master_gui.py` |
| Identify party/internal walls | Delivered with heuristic | `extract_building_analysis.py`, advanced mode in `extract_master_gui.py` |
| Include sample data | Delivered | `room.usdz`, `room_data.csv`, `room_analysis.csv` |
| Document setup and usage | Delivered | `README.md`, `QUICKSTART.md`, `INDEX.md` |

## Recommended Workflow

For most users, run:

```bash
python extract_master_gui.py
```

For automation, run:

```bash
python extract_usdz_data.py room.usdz --output room_data.csv
```

## Important Validation Notes

- All geometric measurements come from USD world bounding boxes.
- Facing direction and party wall classification are heuristics.
- Production use should validate critical measurements in a 3D viewer, CAD, or BIM workflow.
