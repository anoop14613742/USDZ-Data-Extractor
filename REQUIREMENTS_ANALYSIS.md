# Requirements Analysis

The extractor is designed for USDZ room scans where geometry is named or grouped with recognizable labels such as `window`, `door`, `wall`, and `floor`.

## Measurement Method

The scripts use Pixar USD to open the scene and compute world-space bounding boxes for each primitive. Measurements are derived as:

- Width: X-axis bounding-box size
- Height: Z-axis bounding-box size
- Depth: Y-axis bounding-box size
- Area: width multiplied by height
- Position: minimum X, Y, and Z bounding-box coordinates

## Classification Method

Objects are classified from the lowercase USD primitive path:

- Paths containing `window` become windows.
- Paths containing `door` become doors.
- Paths containing `wall` become walls.
- Paths containing `floor` become floors.

This approach is simple and fast, but it depends on useful scene naming.

## Advanced Wall Analysis

The advanced analyzer groups walls by spatial proximity and classifies wall type from location within the detected group:

- External wall: near the minimum or maximum X/Y boundary of the wall group.
- Party/internal wall: inside the detected group boundary.

This is a scan-analysis heuristic. It should not be treated as a legal determination of party wall ownership.

## Known Limitations

- USDZ scans may contain simplified or merged geometry.
- Bounding boxes can overestimate dimensions for rotated or irregular objects.
- Wall thickness in LiDAR scans may reflect scan mesh thickness rather than construction thickness.
- Facing direction is estimated from object position, not mesh normals.
- Accurate party wall detection may require mesh normal analysis, semantic labels, or manual confirmation.

## Suggested Improvements

- Add mesh normal analysis for wall orientation.
- Support configurable naming patterns for different scan/export tools.
- Add batch processing for folders of USDZ files.
- Add unit conversion options for feet, inches, or millimeters.
- Add automated tests around CSV formatting and classification helpers.
