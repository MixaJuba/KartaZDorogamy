# Prompt для Gemini / Google AI Studio

Ти працюєш з React + TypeScript + Leaflet застосунком `GeoSituational Planner & Alert Mapping System`.

Потрібно інтегрувати в карту не загальні транспортні дороги, а спеціальний AllRoad baseline для пошуку лісових і польових шляхів у районі Березного / колишнього Березнівського району Рівненської області.

## Дані

Я передаю файли:

- `data/bereznivskyi_historic_raion_boundary.min.geojson` - межа колишнього Березнівського району, OSM relation 1740946.
- `data/inside_boundary_priority_field_check.min.geojson` - рекомендований головний шар, відфільтрований всередину межі району.
- `data/inside_boundary_tracks_forest_field_roads.min.geojson` - колії/track тільки всередині межі району.
- `data/inside_boundary_paths_trails_footways.min.geojson` - стежки/path/footway тільки всередині межі району.
- `data/raion_priority_field_check.min.geojson` - широкий буфер навколо району, не вмикати за замовчуванням.
- `data/raion_tracks_forest_field_roads.min.geojson` - широкий буфер колій/track.
- `data/raion_paths_trails_footways.min.geojson` - широкий буфер стежок/path/footway.
- `data/berezne_priority_field_check.min.geojson` - малий тестовий шар, якщо треба перевірити швидкодію.
- `manifest.json` - опис шарів і рекомендовані стилі.

## Завдання в коді

1. Створи або використай папку `public/data/` і поклади туди `.min.geojson`.
2. Додай у `src/config/layers.ts` нові layer definitions для цих GeoJSON.
3. У `src/components/MapArea.tsx` додай завантаження GeoJSON через `fetch(...)` і відображення через `L.geoJSON(...)`.
4. Додай стилі:
   - `bereznivskyi_historic_raion_boundary`: синій `#2563eb`, товщина 3, пунктир `10 6`, заливка `#2563eb` з прозорістю 0.04.
   - `inside_boundary_priority_field_check`: жовтий `#facc15`, товщина 2.8.
   - `inside_boundary_tracks_forest_field_roads`: помаранчевий `#f97316`, товщина 2.6.
   - `inside_boundary_paths_trails_footways`: зелений `#22c55e`, товщина 2.2, пунктир `4 5`.
5. На popup показуй поля `highway`, `name`, `surface`, `tracktype`, `smoothness`, `access`, `osm_id`.
6. У sidebar додай окремі перемикачі:
   - `Межа Березнівського району`
   - `Лісові/польові дороги + стежки`
   - `Колії / track`
   - `Стежки / path / footway`
7. Не плутай ці шари з існуючим шаром `Транспортні шляхи`. `Транспортні шляхи` може залишитись окремо, але він не вирішує задачу пошуку дрібних лісових стежок.
8. Якщо є супутниковий basemap, GeoJSON-лінії мають бути поверх нього.
9. Якщо є GPS marker поточної позиції, він має бути поверх GeoJSON-шарів.
10. Збережи OpenStreetMap attribution.
11. Старі `raion_*` файли залиш як широкий буфер поза межею. Для основного режиму використовуй `inside_boundary_*`.

## Очікувана поведінка

Користувач відкриває карту, бачить супутникову або OSM-підкладку, вмикає шар `Лісові/польові дороги + стежки`, бачить дрібні колії та стежки поверх карти, може наблизити масштаб, натиснути на лінію і побачити її атрибути. На телефоні GPS показує поточне місце користувача відносно цих ліній.

Використай `integration_snippets/leaflet_geojson_layers.ts` як орієнтир, але адаптуй під існуючу структуру `MapArea.tsx`, `Sidebar.tsx`, `layers.ts` і `types.ts`.
