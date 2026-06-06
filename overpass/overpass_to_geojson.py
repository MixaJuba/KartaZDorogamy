"""
Convert Overpass JSON with `out tags geom` ways into GeoJSON LineString features.

Usage:
  python overpass/overpass_to_geojson.py data/osm_berezne_roads_tracks.overpass.json data/osm_berezne_roads_tracks.geojson
"""

from __future__ import annotations

import json
import sys
from pathlib import Path


ROAD_LIKE = {
    "motorway",
    "trunk",
    "primary",
    "secondary",
    "tertiary",
    "unclassified",
    "residential",
    "service",
    "track",
    "path",
    "footway",
    "cycleway",
    "bridleway",
    "living_street",
    "road",
}


def confidence_hint(tags: dict) -> str:
    highway = tags.get("highway", "")
    surface = tags.get("surface", "")
    tracktype = tags.get("tracktype", "")
    access = tags.get("access", "")

    if highway in {"primary", "secondary", "tertiary", "residential", "unclassified"}:
        return "mapped_road"
    if highway == "track" or tracktype:
        return "mapped_track"
    if highway in {"path", "footway", "bridleway"}:
        return "mapped_path"
    if surface in {"unpaved", "ground", "dirt", "grass", "sand", "gravel"}:
        return "mapped_unpaved"
    if access in {"private", "no"}:
        return "restricted_or_private"
    return "mapped_other"


def main() -> int:
    if len(sys.argv) != 3:
        print(__doc__.strip(), file=sys.stderr)
        return 2

    src = Path(sys.argv[1])
    dst = Path(sys.argv[2])
    data = json.loads(src.read_text(encoding="utf-8"))

    features = []
    for element in data.get("elements", []):
        if element.get("type") != "way":
            continue
        tags = element.get("tags", {})
        highway = tags.get("highway")
        if highway and highway not in ROAD_LIKE:
            continue
        geometry = element.get("geometry", [])
        coords = [[pt["lon"], pt["lat"]] for pt in geometry if "lon" in pt and "lat" in pt]
        if len(coords) < 2:
            continue

        properties = {
            "osm_id": element.get("id"),
            "highway": highway,
            "name": tags.get("name"),
            "surface": tags.get("surface"),
            "tracktype": tags.get("tracktype"),
            "smoothness": tags.get("smoothness"),
            "access": tags.get("access"),
            "source": "OpenStreetMap via Overpass",
            "confidence_hint": confidence_hint(tags),
        }
        features.append({
            "type": "Feature",
            "geometry": {"type": "LineString", "coordinates": coords},
            "properties": properties,
        })

    collection = {
        "type": "FeatureCollection",
        "name": "osm_berezne_roads_tracks",
        "features": features,
    }

    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_text(json.dumps(collection, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Saved {len(features)} OSM road/track features to {dst}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

