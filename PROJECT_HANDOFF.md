# Project Handoff

## Мета

`КартаЗДорогами / AllRoad` допомагає у польовій перевірці лісових і польових доріг, колій та стежок у межах колишнього Березнівського району. Практичний сценарій: людина з телефоном бачить GPS-позицію, супутникову підкладку і всі відомі OSM-проходи/проїзди, щоб перевіряти підозрілі під'їзди до вирубок.

## Головна логіка шарів

- `data/bereznivskyi_historic_raion_boundary.geojson` - історична межа району.
- `data/bereznivskyi_inside_boundary_all_paths.geojson` - основний повний районний OSM baseline.
- `gemini_handoff/data/inside_boundary_priority_field_check.min.geojson` - головний легкий шар для веб/AI Studio.
- `gemini_handoff/data/inside_boundary_tracks_forest_field_roads.min.geojson` - колії/track у межі району.
- `gemini_handoff/data/inside_boundary_paths_trails_footways.min.geojson` - стежки/path/footway у межі району.
- `gemini_handoff/data/raion_*.geojson` - ширший буфер, не основний режим.

## UX-рішення для польової карти

Для польової роботи не треба розфарбовувати `track`, `path`, `footway`, `service` різними стилями як головну поведінку. Краще:

- один основний шар `Усі проходи/проїзди`;
- яскравий суцільний жовтий стиль поверх супутника;
- темний halo/outline під лінією;
- тип дороги показувати в popup, а не кольором;
- пунктир залишити для межі району і ручних `suspected` candidates.

## Що доробляти далі

1. Додати веб-режим малювання ручних ліній `suspected`.
2. Додати статуси `suspected`, `verified`, `rejected`.
3. Додати експорт ручних ліній у GeoJSON/KML.
4. Додати GPS marker у mobile/web app.
5. Додати супутниковий basemap як підкладку.
6. Додати QField-ready project або інструкцію для QGIS/QField.

## Не робити

- Не замінювати AllRoad шари шаром `Транспортні шляхи`; він показує великі дороги, а не лісові стежки.
- Не називати OSM baseline "усі реальні стежки".
- Не робити автоматичні висновки про незаконну рубку без польової перевірки.
- Не комітити секрети, токени, паролі, raw API credentials.
