"""
Convert an OSM/Overpass boundary relation with way geometries into GeoJSON.

Usage:
  python overpass/boundary_to_geojson.py data/boundary.overpass.json data/boundary.geojson
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any


def coord_key(coord: list[float]) -> tuple[float, float]:
    return (round(float(coord[0]), 7), round(float(coord[1]), 7))


def close_ring(coords: list[list[float]]) -> list[list[float]]:
    if coords and coord_key(coords[0]) != coord_key(coords[-1]):
        coords.append(coords[0])
    return coords


def stitch_rings(segments: list[list[list[float]]]) -> list[list[list[float]]]:
    unused = [segment for segment in segments if len(segment) >= 2]
    rings: list[list[list[float]]] = []

    while unused:
        ring = unused.pop(0)
        changed = True

        while changed and coord_key(ring[0]) != coord_key(ring[-1]):
            changed = False
            start = coord_key(ring[0])
            end = coord_key(ring[-1])

            for idx, segment in enumerate(unused):
                seg_start = coord_key(segment[0])
                seg_end = coord_key(segment[-1])

                if seg_start == end:
                    ring.extend(segment[1:])
                elif seg_end == end:
                    ring.extend(list(reversed(segment[:-1])))
                elif seg_end == start:
                    ring = segment[:-1] + ring
                elif seg_start == start:
                    ring = list(reversed(segment[1:])) + ring
                else:
                    continue

                unused.pop(idx)
                changed = True
                break

        rings.append(close_ring(ring))

    return rings


def bounds_for_coords(coords: Any, bounds: list[float] | None = None) -> list[float]:
    if bounds is None:
        bounds = [180.0, 90.0, -180.0, -90.0]
    if isinstance(coords, list) and len(coords) >= 2 and all(isinstance(x, (int, float)) for x in coords[:2]):
        lon, lat = float(coords[0]), float(coords[1])
        bounds[0] = min(bounds[0], lon)
        bounds[1] = min(bounds[1], lat)
        bounds[2] = max(bounds[2], lon)
        bounds[3] = max(bounds[3], lat)
        return bounds
    if isinstance(coords, list):
        for item in coords:
            bounds_for_coords(item, bounds)
    return bounds


def main() -> int:
    if len(sys.argv) != 3:
        print(__doc__.strip(), file=sys.stderr)
        return 2

    src = Path(sys.argv[1])
    dst = Path(sys.argv[2])
    data = json.loads(src.read_text(encoding="utf-8"))

    relation = next((e for e in data.get("elements", []) if e.get("type") == "relation"), None)
    if not relation:
        raise RuntimeError("No relation element found")

    ways = {
        element["id"]: element
        for element in data.get("elements", [])
        if element.get("type") == "way" and element.get("geometry")
    }

    outer_segments = []
    for member in relation.get("members", []):
        if member.get("type") != "way" or member.get("role") not in {"outer", ""}:
            continue
        way = ways.get(member.get("ref"))
        if not way:
            continue
        coords = [[round(pt["lon"], 6), round(pt["lat"], 6)] for pt in way.get("geometry", [])]
        outer_segments.append(coords)

    rings = stitch_rings(outer_segments)
    if not rings:
        raise RuntimeError("No outer rings could be stitched")

    if len(rings) == 1:
        geometry: dict[str, Any] = {"type": "Polygon", "coordinates": rings}
        outline_geometry: dict[str, Any] = {"type": "LineString", "coordinates": rings[0]}
    else:
        geometry = {"type": "MultiPolygon", "coordinates": [[ring] for ring in rings]}
        outline_geometry = {"type": "MultiLineString", "coordinates": rings}

    tags = relation.get("tags", {})
    properties = {
        "osm_id": relation.get("id"),
        "name": tags.get("name") or tags.get("name:uk") or "Березнівський район",
        "name_uk": tags.get("name:uk"),
        "name_en": tags.get("name:en"),
        "boundary": tags.get("boundary"),
        "type": tags.get("type"),
        "koatuu": tags.get("koatuu"),
        "wikidata": tags.get("wikidata"),
        "source": "OpenStreetMap via Overpass",
        "layer_id": "bereznivskyi_historic_raion_boundary",
        "note": "Historic OSM boundary of the former Bereznivskyi/Berezne Raion.",
    }

    features = [
        {
            "type": "Feature",
            "properties": {**properties, "geometry_role": "area"},
            "geometry": geometry,
        },
        {
            "type": "Feature",
            "properties": {**properties, "geometry_role": "outline"},
            "geometry": outline_geometry,
        },
    ]

    collection = {
        "type": "FeatureCollection",
        "name": "bereznivskyi_historic_raion_boundary",
        "bbox": bounds_for_coords(geometry["coordinates"]),
        "features": features,
    }

    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_text(json.dumps(collection, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Saved {len(rings)} ring(s) to {dst}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
