# AllRoad -> Gemini AI Studio handoff

Цей пакет передає в Gemini саме ті шари, які потрібні для лісу/поля: колії, польові дороги, стежки, footway/path/track та інші дрібні OSM-лінії для польової перевірки.

## Що завантажити в Google AI Studio

Передай Gemini ці файли:

1. `PROMPT_FOR_GEMINI.md` - готовий текст-завдання.
2. `manifest.json` - опис шарів, стилів і кількості об'єктів.
3. `data/bereznivskyi_historic_raion_boundary.min.geojson` - межа колишнього Березнівського району.
4. `data/inside_boundary_priority_field_check.min.geojson` - головний шар всередині межі, його підключати першим.
5. `data/inside_boundary_tracks_forest_field_roads.min.geojson` - колії/track всередині межі.
6. `data/inside_boundary_paths_trails_footways.min.geojson` - стежки/path/footway всередині межі.
7. `data/raion_priority_field_check.min.geojson` - широкий буфер навколо району, вмикати тільки якщо треба бачити запас поза межею.
8. `integration_snippets/leaflet_geojson_layers.ts` - приклад коду для Leaflet.
9. `integration_snippets/layers_config_example.ts` - приклад записів для `src/config/layers.ts`.

Якщо AI Studio лагає на великих файлах, почни тільки з:

- `data/berezne_priority_field_check.min.geojson` для тесту;
- потім заміни на `data/inside_boundary_priority_field_check.min.geojson`.

## Куди класти GeoJSON у React/Vite

Найпростіший варіант:

1. Створити в Gemini-проєкті папку `public/data/`.
2. Покласти туди `.min.geojson`.
3. У коді завантажувати через `fetch("/data/inside_boundary_priority_field_check.min.geojson")`.

Якщо Gemini хоче тримати все в `src/assets`, тоді можна імпортувати URL через Vite:

```ts
import priorityUrl from "../assets/data/inside_boundary_priority_field_check.min.geojson?url";
```

## Головне для інтеграції

- Не заміняти ці шари шаром `Транспортні шляхи`. Транспортні шляхи - це великі дороги, а цей пакет - дрібні лісові/польові лінії.
- Залишити attribution OpenStreetMap у карті.
- Додати окремі перемикачі в sidebar:
  - `Межа Березнівського району`
  - `Лісові/польові дороги + стежки`
  - `Колії / track`
  - `Стежки / path / footway`
- За замовчуванням увімкнути `inside_boundary_priority_field_check`.
- За замовчуванням також увімкнути `bereznivskyi_historic_raion_boundary` як синю пунктирну рамку району.
- На кліку показувати popup з `highway`, `surface`, `tracktype`, `access`, `osm_id`.
- Якщо є супутниковий basemap, ці GeoJSON-лінії мають лежати поверх нього.
- Якщо є GPS на телефоні, marker поточної позиції має бути поверх GeoJSON-шарів.

## Важливе обмеження

Це не магічний список абсолютно всіх реальних троп. Це OSM baseline: все, що вже нанесено або витягнуто з OSM/Overpass. Нові незаконні проїзди, свіжі вирубки та зарослі стежки треба додатково звіряти по супутнику і на місці.
