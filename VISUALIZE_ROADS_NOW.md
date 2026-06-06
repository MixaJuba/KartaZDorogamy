# Як зараз візуалізувати лісові/польові дороги

## 1. Те, що вже є в OSM

Відкрито локальну мапу:

`http://127.0.0.1:8765/overpass/osm_roads_map.html`

Для ширшого покриття колишнього Березнівського району:

`http://127.0.0.1:8765/overpass/osm_raion_roads_map.html`

На ній:

- біле - основні roads/streets;
- жовте - `track`, тобто найважливіші для нас лісові/польові дороги;
- блакитне - paths/footways;
- помаранчеве - unpaved/ground/gravel;
- червоне - private/restricted.

Завантажено:

- `data/osm_berezne_roads_tracks.overpass.json`
- `data/osm_berezne_roads_tracks.geojson`

Результат: `2399` OSM road/track/path features, з них `794` tracks і `278` paths.

Для телефона готові exports у папці `mobile/exports`:

- `tracks_forest_field_roads.kml` - головний шар;
- `paths_trails_footways.kml` - тропи/стежки;
- `priority_field_check.kml` - tracks + paths + unpaved/private;
- `all_osm_roads_tracks_paths.kml` - все разом.

Райональні exports по історичній межі:

- `inside_priority_field_check.kml` - головний шар для польової перевірки в межі району;
- `inside_tracks_forest_field_roads.kml` - колії/track у межі;
- `inside_paths_trails_footways.kml` - стежки/path/footway у межі;
- `inside_all_osm_roads_tracks_paths.kml` - усі OSM-лінії в межі.

Ширший buffer exports, якщо треба бачити запас поза межею:

- `raion_priority_field_check.kml`;
- `raion_tracks_forest_field_roads.kml`;
- `raion_paths_trails_footways.kml`;
- `raion_all_osm_roads_tracks_paths.kml`.

Польова інструкція: [mobile/MOBILE_FIELD_WORKFLOW.md](mobile/MOBILE_FIELD_WORKFLOW.md).

## 2. Те, чого немає в OSM

Шукати не по OSM, а по супутнику:

1. Відкрити Copernicus Browser на Березне.
2. Вибрати Sentinel-2 L2A, якщо доступний; якщо ні - L1C.
3. Взяти чисту дату без хмар/снігу.
4. Перемикати:
   - True Color;
   - False Color / CIR;
   - NDVI;
   - NDWI;
   - custom yellow candidate script з папки `copernicus`.
5. Об'єкт цікавий, якщо:
   - лінійний;
   - жовтий/світлий на custom layer;
   - не має відповідника на OSM мапі;
   - веде до поля, вирубки, водойми, кар'єру, майданчика;
   - повторюється на кількох датах.

## 3. QGIS варіант

1. Додати `data/osm_berezne_roads_tracks.geojson`.
2. Додати супутникову підкладку або Sentinel-2 raster.
3. Вручну створити шар `candidate_roads.gpkg`.
4. Обводити тільки ті лінії, яких немає в OSM або які виглядають новими.
5. Поля:
   - `confidence`: high / medium / low;
   - `osm_present`: yes / no;
   - `evidence`: RGB/CIR/NDVI/NDWI/yellow;
   - `dates`;
   - `notes`.

## 4. Головне правило

OSM показує вже відомі дороги. Супутниковий yellow/CIR/NDVI workflow потрібен саме для того, щоб знайти лінії, яких на OSM немає.
