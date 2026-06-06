from __future__ import annotations

import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "gemini_handoff" / "data"

SOURCES = [
    {
        "id": "raion_priority_field_check",
        "src": ROOT / "mobile" / "exports" / "raion_priority_field_check.geojson",
        "out": OUT / "raion_priority_field_check.min.geojson",
        "title": "Головний шар: лісові/польові дороги + стежки",
        "style": {"color": "#facc15", "weight": 2.8, "opacity": 0.95},
        "purpose": "Use this first. It combines mapped tracks, paths, footways, unpaved/private/unknown lines for field checks.",
    },
    {
        "id": "raion_tracks_forest_field_roads",
        "src": ROOT / "mobile" / "exports" / "raion_tracks_forest_field_roads.geojson",
        "out": OUT / "raion_tracks_forest_field_roads.min.geojson",
        "title": "Лісові та польові колії / track",
        "style": {"color": "#f97316", "weight": 2.6, "opacity": 0.9},
        "purpose": "Mapped OSM highway=track and similar field/forest vehicle lines.",
    },
    {
        "id": "raion_paths_trails_footways",
        "src": ROOT / "mobile" / "exports" / "raion_paths_trails_footways.geojson",
        "out": OUT / "raion_paths_trails_footways.min.geojson",
        "title": "Стежки / paths / footways",
        "style": {"color": "#22c55e", "weight": 2.2, "opacity": 0.95, "dashArray": "4 5"},
        "purpose": "Mapped OSM highway=path/footway/bridleway/cycleway-like trails.",
    },
    {
        "id": "berezne_priority_field_check",
        "src": ROOT / "mobile" / "exports" / "priority_field_check.geojson",
        "out": OUT / "berezne_priority_field_check.min.geojson",
        "title": "Менший тестовий шар навколо Березного",
        "style": {"color": "#facc15", "weight": 2.8, "opacity": 0.95},
        "purpose": "Small local test layer if the full raion file is too heavy for the editor.",
    },
]

BOUNDARY_SOURCE = {
    "id": "bereznivskyi_historic_raion_boundary",
    "src": ROOT / "data" / "bereznivskyi_historic_raion_boundary.geojson",
    "out": OUT / "bereznivskyi_historic_raion_boundary.min.geojson",
    "title": "Межа колишнього Березнівського району",
    "style": {
        "color": "#2563eb",
        "weight": 3,
        "opacity": 0.95,
        "fillColor": "#2563eb",
        "fillOpacity": 0.04,
        "dashArray": "10 6",
    },
    "purpose": "Historic OSM boundary outline used to show the working district perimeter on the map.",
}

KEEP_PROPS = [
    "osm_id",
    "highway",
    "name",
    "surface",
    "tracktype",
    "smoothness",
    "access",
    "confidence_hint",
]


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


def collect_positions(coords: Any) -> list[list[float]]:
    if isinstance(coords, list) and len(coords) >= 2 and all(isinstance(x, (int, float)) for x in coords[:2]):
        return [[float(coords[0]), float(coords[1])]]
    positions: list[list[float]] = []
    if isinstance(coords, list):
        for item in coords:
            positions.extend(collect_positions(item))
    return positions


def feature_touches_ring(feature: dict[str, Any], ring: list[list[float]]) -> bool:
    geometry = feature.get("geometry") or {}
    for point in collect_positions(geometry.get("coordinates")):
        if point_in_ring(point, ring):
            return True
    return False


def round_coords(value: Any, decimals: int = 6) -> Any:
    if isinstance(value, list):
        if value and all(isinstance(x, (int, float)) for x in value):
            return [round(float(value[0]), decimals), round(float(value[1]), decimals)]
        return [round_coords(item, decimals) for item in value]
    return value


def bounds_for_geometry(geometry: dict[str, Any], bounds: list[float] | None = None) -> list[float]:
    if bounds is None:
        bounds = [180.0, 90.0, -180.0, -90.0]

    def walk(coords: Any) -> None:
        if isinstance(coords, list) and len(coords) >= 2 and all(isinstance(x, (int, float)) for x in coords[:2]):
            lon, lat = float(coords[0]), float(coords[1])
            bounds[0] = min(bounds[0], lon)
            bounds[1] = min(bounds[1], lat)
            bounds[2] = max(bounds[2], lon)
            bounds[3] = max(bounds[3], lat)
            return
        if isinstance(coords, list):
            for item in coords:
                walk(item)

    walk(geometry.get("coordinates"))
    return bounds


def feature_kind(props: dict[str, Any]) -> str:
    hint = props.get("confidence_hint")
    if hint:
        return str(hint)
    highway = props.get("highway")
    if highway in {"path", "footway", "bridleway", "cycleway", "steps"}:
        return "mapped_path"
    if highway == "track":
        return "mapped_track"
    return "mapped_unpaved_or_minor"


def simplify_feature(feature: dict[str, Any], layer_id: str) -> dict[str, Any]:
    props = feature.get("properties") or {}
    clean_props = {key: props.get(key) for key in KEEP_PROPS if props.get(key) not in (None, "")}
    clean_props["layer_id"] = layer_id
    clean_props["kind"] = feature_kind(props)
    clean_props["source"] = "OpenStreetMap via Overpass export generated by AllRoad"

    geometry = feature.get("geometry") or {}
    return {
        "type": "Feature",
        "properties": clean_props,
        "geometry": {
            "type": geometry.get("type"),
            "coordinates": round_coords(geometry.get("coordinates")),
        },
    }


def simplify_boundary_feature(feature: dict[str, Any], layer_id: str) -> dict[str, Any]:
    props = feature.get("properties") or {}
    clean_props = {
        "osm_id": props.get("osm_id"),
        "name": props.get("name"),
        "name_uk": props.get("name_uk"),
        "name_en": props.get("name_en"),
        "boundary": props.get("boundary"),
        "geometry_role": props.get("geometry_role"),
        "wikidata": props.get("wikidata"),
        "layer_id": layer_id,
        "source": "OpenStreetMap via Overpass export generated by AllRoad",
    }
    clean_props = {key: value for key, value in clean_props.items() if value not in (None, "")}
    geometry = feature.get("geometry") or {}
    return {
        "type": "Feature",
        "properties": clean_props,
        "geometry": {
            "type": geometry.get("type"),
            "coordinates": round_coords(geometry.get("coordinates")),
        },
    }


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    manifest_layers = []
    source_feature_cache: dict[str, list[dict[str, Any]]] = {}

    for layer in SOURCES:
        data = json.loads(layer["src"].read_text(encoding="utf-8"))
        features = [simplify_feature(feature, layer["id"]) for feature in data.get("features", [])]
        source_feature_cache[layer["id"]] = features

        bounds: list[float] | None = None
        for feature in features:
            bounds = bounds_for_geometry(feature["geometry"], bounds)

        output = {
            "type": "FeatureCollection",
            "name": layer["id"],
            "features": features,
        }
        layer["out"].write_text(
            json.dumps(output, ensure_ascii=False, separators=(",", ":")),
            encoding="utf-8",
        )

        manifest_layers.append(
            {
                "id": layer["id"],
                "title": layer["title"],
                "file": f"data/{layer['out'].name}",
                "feature_count": len(features),
                "bounds_wgs84": bounds,
                "style": layer["style"],
                "purpose": layer["purpose"],
            }
        )

    boundary_data = json.loads(BOUNDARY_SOURCE["src"].read_text(encoding="utf-8"))
    boundary_features = [
        simplify_boundary_feature(feature, BOUNDARY_SOURCE["id"])
        for feature in boundary_data.get("features", [])
    ]
    boundary_bounds: list[float] | None = None
    for feature in boundary_features:
        boundary_bounds = bounds_for_geometry(feature["geometry"], boundary_bounds)
    BOUNDARY_SOURCE["out"].write_text(
        json.dumps(
            {
                "type": "FeatureCollection",
                "name": BOUNDARY_SOURCE["id"],
                "features": boundary_features,
            },
            ensure_ascii=False,
            separators=(",", ":"),
        ),
        encoding="utf-8",
    )
    manifest_layers.insert(
        0,
        {
            "id": BOUNDARY_SOURCE["id"],
            "title": BOUNDARY_SOURCE["title"],
            "file": f"data/{BOUNDARY_SOURCE['out'].name}",
            "feature_count": len(boundary_features),
            "bounds_wgs84": boundary_bounds,
            "style": BOUNDARY_SOURCE["style"],
            "purpose": BOUNDARY_SOURCE["purpose"],
        },
    )

    boundary_area = next(
        (
            feature
            for feature in boundary_features
            if feature.get("geometry", {}).get("type") == "Polygon"
            and feature.get("properties", {}).get("geometry_role") == "area"
        ),
        None,
    )
    boundary_ring = boundary_area["geometry"]["coordinates"][0] if boundary_area else None
    filtered_recommended_id = "inside_boundary_priority_field_check"
    if boundary_ring:
        filtered_defs = [
            (
                "raion_priority_field_check",
                filtered_recommended_id,
                "У межі району: лісові/польові дороги + стежки",
                "data/inside_boundary_priority_field_check.min.geojson",
                "Same as priority layer, but filtered to the historic Bereznivskyi Raion boundary.",
                {"color": "#facc15", "weight": 2.8, "opacity": 0.95},
            ),
            (
                "raion_tracks_forest_field_roads",
                "inside_boundary_tracks_forest_field_roads",
                "У межі району: колії / track",
                "data/inside_boundary_tracks_forest_field_roads.min.geojson",
                "Forest/field track lines filtered to the historic Bereznivskyi Raion boundary.",
                {"color": "#f97316", "weight": 2.6, "opacity": 0.9},
            ),
            (
                "raion_paths_trails_footways",
                "inside_boundary_paths_trails_footways",
                "У межі району: стежки / path / footway",
                "data/inside_boundary_paths_trails_footways.min.geojson",
                "Path/footway/trail lines filtered to the historic Bereznivskyi Raion boundary.",
                {"color": "#22c55e", "weight": 2.2, "opacity": 0.95, "dashArray": "4 5"},
            ),
        ]

        insert_at = 1
        for source_id, filtered_id, title, file_name, purpose, style in filtered_defs:
            filtered_features = []
            for feature in source_feature_cache[source_id]:
                if not feature_touches_ring(feature, boundary_ring):
                    continue
                filtered = json.loads(json.dumps(feature, ensure_ascii=False))
                filtered["properties"]["layer_id"] = filtered_id
                filtered_features.append(filtered)

            out_path = ROOT / "gemini_handoff" / file_name
            out_path.write_text(
                json.dumps(
                    {"type": "FeatureCollection", "name": filtered_id, "features": filtered_features},
                    ensure_ascii=False,
                    separators=(",", ":"),
                ),
                encoding="utf-8",
            )

            filtered_bounds: list[float] | None = None
            for feature in filtered_features:
                filtered_bounds = bounds_for_geometry(feature["geometry"], filtered_bounds)

            manifest_layers.insert(
                insert_at,
                {
                    "id": filtered_id,
                    "title": title,
                    "file": file_name,
                    "feature_count": len(filtered_features),
                    "bounds_wgs84": filtered_bounds,
                    "style": style,
                    "purpose": purpose,
                },
            )
            insert_at += 1

    manifest = {
        "package": "AllRoad Gemini handoff",
        "generated_for": "Березнівський район / Berezne area forest-field tracks and trails",
        "data_license_note": "Derived from OpenStreetMap data via Overpass. Keep OpenStreetMap attribution in the map UI.",
        "important_warning": "These are OSM-mapped baseline roads/tracks/paths, not a guarantee that every real newly cut or overgrown path exists in the data.",
        "recommended_first_layer": filtered_recommended_id,
        "recommended_wider_buffer_layer": "raion_priority_field_check",
        "recommended_boundary_layer": BOUNDARY_SOURCE["id"],
        "layers": manifest_layers,
    }
    (ROOT / "gemini_handoff" / "manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    print(json.dumps(manifest, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
