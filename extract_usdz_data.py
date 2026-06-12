#!/usr/bin/env python3
"""Basic command-line USDZ data extractor.

This script extracts windows, doors, walls, and floors from a USDZ file using
Pixar USD bounding boxes, then writes a flat CSV for quick analysis.
"""

from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path
from typing import Dict, Iterable, List, Optional

try:
    import pxr.Usd as Usd
    import pxr.UsdGeom as UsdGeom
except ImportError:  # pragma: no cover - handled at runtime for user clarity
    Usd = None
    UsdGeom = None


Element = Dict[str, object]


def _require_usd() -> bool:
    if Usd is not None and UsdGeom is not None:
        return True

    print("Error: USD libraries are not installed.")
    print("Install them with: python -m pip install -r requirements.txt")
    return False


def _classify_prim(prim_path: str) -> Optional[str]:
    path_lower = prim_path.lower()
    if "window" in path_lower:
        return "Window"
    if "door" in path_lower:
        return "Door"
    if "wall" in path_lower:
        return "Wall"
    if "floor" in path_lower:
        return "Floor"
    return None


def _window_facing_direction(position_x: float, position_y: float) -> str:
    if abs(position_x) > abs(position_y):
        return "East" if position_x > 0 else "West"
    return "North" if position_y > 0 else "South"


def _element_from_prim(prim, bbox_cache) -> Optional[Element]:
    prim_path = str(prim.GetPath())
    data_type = _classify_prim(prim_path)
    if data_type is None:
        return None

    bounds = bbox_cache.ComputeWorldBound(prim).GetRange()
    if bounds.IsEmpty():
        return None

    min_pt = bounds.GetMin()
    max_pt = bounds.GetMax()

    width = round(abs(max_pt[0] - min_pt[0]), 3)
    height = round(abs(max_pt[2] - min_pt[2]), 3)
    depth = round(abs(max_pt[1] - min_pt[1]), 3)
    pos_x = round(min_pt[0], 3)
    pos_y = round(min_pt[1], 3)
    pos_z = round(min_pt[2], 3)
    facing = _window_facing_direction(pos_x, pos_y) if data_type == "Window" else "N/A"

    return {
        "data_type": data_type,
        "name": prim_path,
        "width": width,
        "height": height,
        "depth": depth,
        "position_x": pos_x,
        "position_y": pos_y,
        "position_z": pos_z,
        "facing_direction": facing,
        "area": round(width * height, 3),
    }


def _walk_prims(prim) -> Iterable[object]:
    yield prim
    for child in prim.GetChildren():
        yield from _walk_prims(child)


def extract_usdz_data(usdz_file: Path) -> List[Element]:
    if not _require_usd():
        raise RuntimeError("USD libraries are not installed")

    stage = Usd.Stage.Open(str(usdz_file))
    if not stage:
        raise RuntimeError(f"Could not open USDZ file: {usdz_file}")

    bbox_cache = UsdGeom.BBoxCache(Usd.TimeCode.Default(), ["default"])
    elements: List[Element] = []

    for prim in _walk_prims(stage.GetPseudoRoot()):
        try:
            element = _element_from_prim(prim, bbox_cache)
        except Exception:
            element = None

        if element is not None:
            elements.append(element)

    return elements


def export_to_csv(elements: List[Element], output_file: Path) -> None:
    output_file.parent.mkdir(parents=True, exist_ok=True)

    with output_file.open("w", newline="", encoding="utf-8") as csvfile:
        writer = csv.writer(csvfile)
        writer.writerow(
            [
                "Data Type",
                "Name",
                "Width (m)",
                "Height (m)",
                "Depth (m)",
                "Position X",
                "Position Y",
                "Position Z",
                "Facing Direction",
                "Area (m2)",
            ]
        )

        for element in elements:
            writer.writerow(
                [
                    element["data_type"],
                    element["name"],
                    element["width"],
                    element["height"],
                    element["depth"],
                    element["position_x"],
                    element["position_y"],
                    element["position_z"],
                    element["facing_direction"],
                    element["area"],
                ]
            )


def print_summary(elements: List[Element], output_file: Path) -> None:
    counts = {"Window": 0, "Door": 0, "Wall": 0, "Floor": 0}
    for element in elements:
        counts[str(element["data_type"])] += 1

    print("Extraction summary")
    print("-" * 40)
    for data_type in ["Window", "Door", "Wall", "Floor"]:
        print(f"{data_type}s: {counts[data_type]}")
    print(f"Total elements: {len(elements)}")
    print(f"CSV exported to: {output_file}")


def parse_args(argv: Optional[List[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Extract geometric data from a USDZ file.")
    parser.add_argument(
        "usdz_file",
        nargs="?",
        default="room.usdz",
        help="Path to the USDZ file. Defaults to room.usdz.",
    )
    parser.add_argument(
        "-o",
        "--output",
        default="room_data.csv",
        help="Output CSV path. Defaults to room_data.csv.",
    )
    return parser.parse_args(argv)


def main(argv: Optional[List[str]] = None) -> int:
    args = parse_args(argv)
    usdz_file = Path(args.usdz_file)
    output_file = Path(args.output)

    if not usdz_file.exists():
        print(f"Error: USDZ file not found: {usdz_file}")
        return 1

    try:
        elements = extract_usdz_data(usdz_file)
        export_to_csv(elements, output_file)
        print_summary(elements, output_file)
    except RuntimeError as exc:
        print(f"Error: {exc}")
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())
