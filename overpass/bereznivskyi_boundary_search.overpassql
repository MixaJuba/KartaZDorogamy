[out:json][timeout:180];
/*
  Search possible OSM boundary relations for the former Berezne/Bereznivskyi Raion.
  The raion was abolished in Ukraine's 2020 administrative reform, so it may be
  stored as historic/old_name or missing from active administrative boundaries.
*/
(
  relation["name"="Березнівський район"];
  relation["name:uk"="Березнівський район"];
  relation["name:en"="Berezne Raion"];
  relation["name:en"="Bereznivskyi Raion"];
  relation["old_name"="Березнівський район"];
  relation["old_name:uk"="Березнівський район"];
  relation["wikidata"="Q816271"];
);
out tags geom;
