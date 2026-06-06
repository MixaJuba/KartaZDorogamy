"""
Filter a GeoJSON FeatureCollection to features that touch a boundary polygon.

This keeps whole input features when at least one coordinate falls inside the
boundary. It is intentionally conservative for OSM ways that cross the edge.

Usage:
  python overpass/filter_geojson_by_boundary.py input.geojson boundary.geojson output.geojson
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any


def collect_positions(coords: Any) -> list[list[float]]:
    if isinstance(coords, list) and len(coords) >= 2 and all(isinstance(x, (int, float)) for x in coords[:2]):
        return [[float(coords[0]), float(coords[1])]]
    positions: list[list[float]] = []
    if isinstance(coords, list):
        for item in coords:
            positions.extend(collect_positions(item))
    return positions


def point_in_ring(point: list[float], ring: list[list[float]]) -> bool:
    x, y = float(point[0]), float(point[1])
    inside = False
    j = len(ring) - 1
    for i in range(len(ring)):
        xi, yi = float(ring[i][0]), float(ring[i][1])
        xj, yj = float(ring[j][0]), float(ring[j][1])
        if (yi > y) != (yj > y):
            x_intersection = (xj - xi) * (y - yi) / ((yj - yi) or 1e-12) + xi
            if x < x_intersection:
                inside = not inside
        j = i
    return inside


def ring_bounds(ring: list[list[float]]) -> list[float]:
    lons = [float(point[0]) for point in ring]
    lats = [float(point[1]) for point in ring]
    return [min(lons), min(lats), max(lons), max(lats)]


def touches_boundary(feature: dict[str, Any], ring: list[list[float]], bbox: list[float]) -> bool:
    for point in collect_positions((feature.get("geometry") or {}).get("coordinates")):
        lon, lat = point
        if lon < bbox[0] or lon > bbox[2] or lat < bbox[1] or lat > bbox[3]:
            continue
        if point_in_ring(point, ring):
            return True
    return False


def main() -> int:
    if len(sys.argv) != 4:
        print(__doc__.strip(), file=sys.stderr)
        return 2

    src = Path(sys.argv[1])
    boundary_path = Path(sys.argv[2])
    dst = Path(sys.argv[3])

    source = json.loads(src.read_text(encoding="utf-8"))
    boundary = json.loads(boundary_path.read_text(encoding="utf-8"))
    boundary_area = next(
        (
            feature
            for feature in boundary.get("features", [])
            if (feature.get("geometry") or {}).get("type") == "Polygon"
        ),
        None,
    )
    if not boundary_area:
        raise RuntimeError("Boundary GeoJSON does not contain a Polygon feature")

    ring = boundary_area["geometry"]["coordinates"][0]
    bbox = ring_bounds(ring)
    filtered = [
        feature
        for feature in source.get("features", [])
        if touches_boundary(feature, ring, bbox)
    ]

    output = {
        "type": "FeatureCollection",
        "name": "bereznivskyi_inside_boundary_all_paths",
        "features": filtered,
    }
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_text(json.dumps(output, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Saved {len(filtered)} of {len(source.get('features', []))} features to {dst}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
