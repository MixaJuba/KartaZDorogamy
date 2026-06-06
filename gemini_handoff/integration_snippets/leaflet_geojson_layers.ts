import L from "leaflet";

export type ForestTrailLayerDef = {
  id: string;
  name: string;
  url: string;
  color: string;
  weight: number;
  opacity?: number;
  dashArray?: string;
};

export const FOREST_TRAIL_LAYERS: ForestTrailLayerDef[] = [
  {
    id: "bereznivskyi_historic_raion_boundary",
    name: "Межа Березнівського району",
    url: "/data/bereznivskyi_historic_raion_boundary.min.geojson",
    color: "#2563eb",
    weight: 3,
    opacity: 0.95,
    dashArray: "10 6",
  },
  {
    id: "inside_boundary_priority_field_check",
    name: "У межі району: дороги + стежки",
    url: "/data/inside_boundary_priority_field_check.min.geojson",
    color: "#facc15",
    weight: 2.8,
    opacity: 0.95,
  },
  {
    id: "inside_boundary_tracks_forest_field_roads",
    name: "У межі району: колії / track",
    url: "/data/inside_boundary_tracks_forest_field_roads.min.geojson",
    color: "#f97316",
    weight: 2.6,
    opacity: 0.9,
  },
  {
    id: "inside_boundary_paths_trails_footways",
    name: "У межі району: стежки / path / footway",
    url: "/data/inside_boundary_paths_trails_footways.min.geojson",
    color: "#22c55e",
    weight: 2.2,
    opacity: 0.95,
    dashArray: "4 5",
  },
];

function lineStyle(feature: GeoJSON.Feature, def: ForestTrailLayerDef): L.PathOptions {
  if (def.id === "bereznivskyi_historic_raion_boundary") {
    return {
      color: "#2563eb",
      weight: 3,
      opacity: 0.95,
      fillColor: "#2563eb",
      fillOpacity: 0.04,
      dashArray: "10 6",
    };
  }

  const kind = String(feature.properties?.kind ?? "");
  const highway = String(feature.properties?.highway ?? "");

  if (kind.includes("path") || ["path", "footway", "bridleway"].includes(highway)) {
    return {
      color: "#22c55e",
      weight: Math.max(2, def.weight - 0.4),
      opacity: def.opacity ?? 0.95,
      dashArray: "4 5",
    };
  }

  if (highway === "track") {
    return {
      color: "#f97316",
      weight: def.weight,
      opacity: def.opacity ?? 0.9,
    };
  }

  return {
    color: def.color,
    weight: def.weight,
    opacity: def.opacity ?? 0.9,
    dashArray: def.dashArray,
  };
}

function popupHtml(feature: GeoJSON.Feature): string {
  const p = feature.properties ?? {};
  const rows = [
    ["Тип", p.highway],
    ["Назва", p.name],
    ["Покриття", p.surface],
    ["Tracktype", p.tracktype],
    ["Проїзд", p.access],
    ["OSM id", p.osm_id],
  ].filter(([, value]) => value !== undefined && value !== null && value !== "");

  return `
    <div style="font-size:12px;line-height:1.35">
      <strong>OSM стежка / колія</strong>
      ${rows.map(([label, value]) => `<div><b>${label}:</b> ${String(value)}</div>`).join("")}
    </div>
  `;
}

export async function addForestTrailLayer(
  map: L.Map,
  def: ForestTrailLayerDef,
): Promise<L.GeoJSON> {
  const response = await fetch(def.url);
  if (!response.ok) {
    throw new Error(`Cannot load ${def.url}: ${response.status}`);
  }

  const geojson = (await response.json()) as GeoJSON.FeatureCollection;
  const layer = L.geoJSON(geojson, {
    style: (feature) => lineStyle(feature as GeoJSON.Feature, def),
    onEachFeature: (feature, leafletLayer) => {
      leafletLayer.bindPopup(popupHtml(feature as GeoJSON.Feature));
    },
  });

  layer.addTo(map);
  return layer;
}

export async function addAllForestTrailLayers(
  map: L.Map,
  visibleLayerIds = ["bereznivskyi_historic_raion_boundary", "inside_boundary_priority_field_check"],
): Promise<Record<string, L.GeoJSON>> {
  const loaded: Record<string, L.GeoJSON> = {};

  for (const def of FOREST_TRAIL_LAYERS) {
    if (!visibleLayerIds.includes(def.id)) continue;
    loaded[def.id] = await addForestTrailLayer(map, def);
  }

  return loaded;
}
