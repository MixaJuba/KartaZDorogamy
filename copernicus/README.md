# Copernicus / Sentinel-2 visualization fallback

Ціль: без Planet entitlement швидко підсвітити на безкоштовних Sentinel-2 знімках широкі лісові дороги, польові проїзди, просіки, оголений грунт і свіжі порушення рослинності.

Важливо: Sentinel-2 має 10 м/px на B02/B03/B04/B08 і 20 м/px на B11. Це добре для широких просік, нових вирубок, польових смуг і доріг від приблизно 10-20 м. Вузькі лісові колії 2-6 м часто не будуть надійно видимі.

## Готові Evalscript

- `sentinel2_l1c_yellow_candidates.js` - для Sentinel-2 L1C, працює з `dataMask`.
- `sentinel2_l2a_yellow_candidates_scl.js` - для Sentinel-2 L2A, краще, бо використовує SCL для відсікання cloud/shadow/water/snow.
- `sentinel2_cir_road_review.js` - CIR / false color для ручного огляду рослинності.

## Практичний порядок у Copernicus Browser

1. Відкрити AOI:
   `lat=51.01953`, `lng=26.75754`, zoom `13`.
2. У `Search` вибрати Sentinel-2.
3. Для першого проходу брати:
   - `Sentinel-2 L2A`, якщо доступний;
   - cloud coverage до `30%`, краще до `10-20%`;
   - дати без снігу й без сильних тіней.
4. Перевірити сезони:
   - квітень-травень: лісові дороги до густого листя;
   - серпень-вересень: сухі польові колії/грунтові смуги;
   - жовтень-листопад: після листопаду, але тіні довші.
5. У `Visualise` включити:
   - True Color;
   - False Color / CIR;
   - NDVI;
   - NDWI;
   - custom script `sentinel2_l2a_yellow_candidates_scl.js` або `sentinel2_l1c_yellow_candidates.js`.
6. Жовтий шар трактувати як candidates, а не як дорогу.
7. Порівняти з OSM GeoJSON з `data/osm_berezne_roads_tracks.geojson`.

## Як читати результат

High-priority candidate:

- жовта/світла лінія має довжину і форму;
- немає відповідної лінії в OSM;
- видно також у CIR або True Color;
- веде до поля, вирубки, водойми, складу деревини, кар'єру або іншої практичної точки;
- повторюється на 2+ датах.

Low-priority / noise:

- край поля;
- сухе русло;
- піщана пляма;
- берег водойми;
- тінь лісу;
- хмара/haze;
- одиничний короткий pixel-artifact.

## Для QGIS

1. Завантажити або підключити Sentinel-2 L2A COG/JP2.
2. Накласти OSM GeoJSON.
3. Візуально додати candidate лінії в окремий GeoPackage шар.
4. Поля атрибутів:
   - `confidence`: high / medium / low;
   - `source`: Sentinel-2 / Copernicus;
   - `date_1`, `date_2`;
   - `osm_present`: yes / no;
   - `notes`.

