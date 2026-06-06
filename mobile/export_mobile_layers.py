"""
Create phone-friendly KML files from the Berezne OSM road/track GeoJSON.

The KML files work in OsmAnd, Google Earth, Maps.me/Organic Maps variants that
support KML import, and many field apps. QField/QGIS should use GeoJSON/GPKG
directly instead.
"""

from __future__ import annotations

import html
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_SRC = ROOT / "data" / "osm_berezne_roads_tracks.geojson"
DEFAULT_OUT = ROOT / "mobile" / "exports"


STYLE_BY_KIND = {
    "mapped_road": ("fffcfcfc", 2.4),
    "mapped_track": ("ff00d7ff", 3.2),  # KML aabbggrr: yellow
    "mapped_path": ("fff2cc56", 2.2),
    "mapped_unpaved": ("ff3290d9", 3.0),
    "restricted_or_private": ("ff5757eb", 3.0),
    "mapped_other": ("ffbdbdbd", 2.0),
}


LAYER_FILTERS = {
    "all_osm_roads_tracks_paths": None,
    "tracks_forest_field_roads": {"mapped_track", "mapped_unpaved"},
    "paths_trails_footways": {"mapped_path"},
    "priority_field_check": {"mapped_track", "mapped_unpaved", "mapped_path", "restricted_or_private"},
}


def esc(value) -> str:
    if value is None:
        return ""
    return html.escape(str(value), quote=True)


def line_coordinates(coords) -> str:
    return " ".join(f"{lon:.7f},{lat:.7f},0" for lon, lat in coords)


def placemark(feature: dict) -> str:
    props = feature.get("properties") or {}
    geom = feature.get("geometry") or {}
    coords = geom.get("coordinates") or []
    kind = props.get("confidence_hint") or "mapped_other"
    name = props.get("name") or props.get("highway") or kind
    description = "<br/>".join(
        f"{label}: {esc(props.get(key))}"
        for label, key in [
            ("osm_id", "osm_id"),
            ("highway", "highway"),
            ("surface", "surface"),
            ("tracktype", "tracktype"),
            ("smoothness", "smoothness"),
            ("access", "access"),
            ("kind", "confidence_hint"),
        ]
    )
    return f"""
    <Placemark>
      <name>{esc(name)}</name>
      <description>{description}</description>
      <styleUrl>#{esc(kind)}</styleUrl>
      <LineString>
        <tessellate>1</tessellate>
        <coordinates>{line_coordinates(coords)}</coordinates>
      </LineString>
    </Placemark>"""


def styles() -> str:
    chunks = []
    for kind, (color, width) in STYLE_BY_KIND.items():
        chunks.append(f"""
    <Style id="{esc(kind)}">
      <LineStyle>
        <color>{color}</color>
        <width>{width}</width>
      </LineStyle>
    </Style>""")
    return "\n".join(chunks)


def write_kml(name: str, features: list[dict]) -> None:
    body = "\n".join(placemark(f) for f in features)
    kml = f"""<?xml version="1.0" encoding="UTF-8"?>
<kml xmlns="http://www.opengis.net/kml/2.2">
  <Document>
    <name>{esc(name)}</name>
{styles()}
{body}
  </Document>
</kml>
"""
    (OUT / f"{name}.kml").write_text(kml, encoding="utf-8")


def write_geojson(name: str, features: list[dict]) -> None:
    collection = {
        "type": "FeatureCollection",
        "name": name,
        "features": features,
    }
    (OUT / f"{name}.geojson").write_text(json.dumps(collection, ensure_ascii=False, indent=2), encoding="utf-8")


def main() -> int:
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("--src", type=Path, default=DEFAULT_SRC)
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT)
    parser.add_argument("--prefix", default="")
    args = parser.parse_args()

    src = args.src
    out = args.out
    prefix = args.prefix

    global OUT
    OUT = out
    OUT.mkdir(parents=True, exist_ok=True)
    data = json.loads(src.read_text(encoding="utf-8"))
    all_features = data.get("features", [])

    for name, allowed in LAYER_FILTERS.items():
        export_name = f"{prefix}{name}" if prefix else name
        if allowed is None:
            features = all_features
        else:
            features = [
                f for f in all_features
                if (f.get("properties") or {}).get("confidence_hint") in allowed
            ]
        write_kml(export_name, features)
        write_geojson(export_name, features)
        print(f"{export_name}: {len(features)} features")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
