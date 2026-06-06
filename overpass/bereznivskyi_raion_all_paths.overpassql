[out:json][timeout:300];
/*
  Bereznivskyi / Berezne Raion full road-track-path extraction.

  This tries old administrative names first. If Overpass returns 0 features,
  use the bbox fallback query `bereznivskyi_raion_bbox_all_paths.overpassql`.
*/
area["boundary"="administrative"]["name:uk"="Березнівський район"]->.a;
(
  way(area.a)["highway"];
  way(area.a)["tracktype"];
  way(area.a)["route"="road"];
);
out tags geom;

