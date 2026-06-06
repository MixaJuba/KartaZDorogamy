[out:json][timeout:180];
/*
  Berezne / Rivne Oblast OSM baseline for road-track comparison.

  BBOX order: south, west, north, east.
  This bbox covers Berezne and surrounding forest-field areas visible around:
  center lat 51.01953, lon 26.75754.
*/
(
  way["highway"](50.9000,26.4500,51.1300,27.0500);
  way["tracktype"](50.9000,26.4500,51.1300,27.0500);
  way["route"="road"](50.9000,26.4500,51.1300,27.0500);
);
out tags geom;

