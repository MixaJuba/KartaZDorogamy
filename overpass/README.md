# Overpass / OSM baseline

Ціль: витягнути з OpenStreetMap усі вже нанесені дороги, tracks, paths і service roads навколо Березного, щоб у QGIS порівняти їх із супутниковими candidates.

## Що створено

- `berezne_roads_tracks.overpassql` - готовий Overpass QL bbox-запит.
- `fetch_berezne_osm.ps1` - завантаження Overpass JSON.
- `overpass_to_geojson.py` - конвертація Overpass JSON у GeoJSON LineString.

## Як запустити

```powershell
powershell -ExecutionPolicy Bypass -File overpass\fetch_berezne_osm.ps1
python overpass\overpass_to_geojson.py data\osm_berezne_roads_tracks.overpass.json data\osm_berezne_roads_tracks.geojson
```

## Як використовувати в QGIS

1. Додати `data/osm_berezne_roads_tracks.geojson`.
2. Стилізувати OSM roads сірим/білим тонким stroke.
3. Поверх додати yellow candidates з Planet/Copernicus/Python.
4. Вибирати пріоритетні об'єкти:
   - yellow line є, OSM line немає;
   - веде до вирубки/водойми/поля/кар'єру;
   - видно на кількох датах;
   - не є краєм поля, руслом, піском або тінню.

## Обмеження

OSM не є ground truth. Дорога може бути не нанесена, нанесена застаріло, мати неправильний тип або бути private/access-restricted. Використовуй OSM як baseline для пошуку missing roads, а не як остаточну істину.

## Локальна HTML-мапа

Після завантаження GeoJSON можна відкрити:

`http://127.0.0.1:8765/overpass/osm_roads_map.html`

Мапа має фільтри для roads, tracks, paths, unpaved та private/restricted ліній.
