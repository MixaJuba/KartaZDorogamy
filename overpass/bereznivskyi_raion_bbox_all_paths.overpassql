[out:json][timeout:300];
/*
  Fallback bbox for the former Bereznivskyi Raion / wider Berezne area.
  BBOX order: south, west, north, east.
  Adjust if you have an authoritative boundary.
*/
(
  way["highway"](50.70,26.05,51.35,27.45);
  way["tracktype"](50.70,26.05,51.35,27.45);
  way["route"="road"](50.70,26.05,51.35,27.45);
);
out tags geom;

