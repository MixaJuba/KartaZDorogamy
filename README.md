# КартаЗДорогами / AllRoad

Практичний GIS-набір для польової перевірки лісових і польових доріг, колій та стежок у межах колишнього Березнівського району Рівненської області.

Головна задача: на супутниковій або OSM-карті швидко бачити всі вже відомі OSM-проходи/проїзди, межу району, а потім вручну звіряти місця, де можуть бути нові під'їзди до незаконних рубок.

## Швидкий старт

```powershell
python -m http.server 8765
```

Після запуску сервера відкрити:

```text
http://127.0.0.1:8765/overpass/osm_raion_roads_map.html
```

Головна локальна карта:

- синій пунктир - історична межа Березнівського району;
- жовтий - лісові/польові колії та важливі OSM-лінії;
- блакитний - стежки/path/footway;
- білий/сірий - інші дороги;
- червоний - restricted/private.

Важливо: OSM baseline не є гарантією, що на місцевості існує кожна стежка, і не гарантує, що всі реальні нові проїзди вже нанесені. Нові/свіжі лінії треба звіряти по супутнику і в полі.

## Найважливіші файли

### Карта

- `overpass/osm_raion_roads_map.html` - основна районна карта.
- `overpass/osm_roads_map.html` - менша карта навколо Березного.

### Дані

- `data/bereznivskyi_historic_raion_boundary.geojson` - межа колишнього Березнівського району.
- `data/bereznivskyi_inside_boundary_all_paths.geojson` - усі OSM-лінії, відфільтровані по межі району.
- `data/osm_berezne_roads_tracks.geojson` - локальний шар навколо Березного.

### Мобільна робота

- `mobile/MOBILE_FIELD_WORKFLOW.md` - як використовувати OsmAnd, QField або Google Earth на телефоні.
- `mobile/exports/*.kml` - готові KML-шари для телефона.
- `mobile/exports/*.geojson` - GeoJSON-шари для QGIS/QField.

### Передача в Gemini / AI Studio

- `gemini_handoff/README_FOR_GEMINI.md` - що саме передавати Gemini.
- `gemini_handoff/PROMPT_FOR_GEMINI.md` - готовий prompt.
- `gemini_handoff/data/inside_boundary_priority_field_check.min.geojson` - головний легкий шар для AI Studio.
- `gemini_handoff/data/bereznivskyi_historic_raion_boundary.min.geojson` - межа району для AI Studio.

### Супутникові candidate-шари

- `copernicus/` - Sentinel-2/Copernicus evalscripts.
- `evalscripts/` - Planet/Sentinel-style yellow candidate evalscripts.
- `python_qgis/road_candidate_pipeline.py` - прототип Python/QGIS pipeline для векторизації кандидатів.

## Для Claude, Codex або іншого агента

Перед продовженням роботи прочитати:

1. `PROJECT_HANDOFF.md`
2. `AGENTS.md`
3. `gemini_handoff/PROMPT_FOR_GEMINI.md`
4. `mobile/MOBILE_FIELD_WORKFLOW.md`

Не змінювати сенс шарів:

- `inside_boundary_*` - основні шари в межах району;
- `raion_*` - ширший буфер навколо району;
- `boundary` - межа, її можна малювати пунктиром;
- для польової роботи бажано мати один яскравий суцільний шар "Усі проходи/проїзди", а тип дороги показувати в popup.

## Відтворення даних

Overpass-запити лежать у `overpass/*.overpassql`.

Основні конвертери:

```powershell
python overpass/overpass_to_geojson.py data/input.overpass.json data/output.geojson
python overpass/boundary_to_geojson.py data/boundary.overpass.json data/boundary.geojson
python overpass/filter_geojson_by_boundary.py data/all.geojson data/boundary.geojson data/inside.geojson
python mobile/export_mobile_layers.py --src data/bereznivskyi_inside_boundary_all_paths.geojson --out mobile/exports --prefix inside
python gemini_handoff/build_gemini_package.py
```

Raw `*.overpass.json` відповіді не комітяться в GitHub, щоб не роздувати репозиторій. Їх можна заново отримати через `overpass/fetch_custom_overpass.ps1`.

## Ліцензії та атрибуція

Код у цьому репозиторії публікується під MIT License.

Геодані похідні від OpenStreetMap через Overpass API. У будь-якій карті або публічному використанні зберігати attribution: `© OpenStreetMap contributors`. Для OSM-даних діють умови Open Database License (ODbL).

## Поточні обмеження

- Супутникові evalscripts підсвічують candidates, але не є фінальним детектором.
- Вузькі стежки під кронами можуть не бути видимими на Sentinel-2/PlanetScope.
- Нові незаконні проїзди можуть бути відсутні в OSM, тому потрібен ручний шар `suspected/verified`.
