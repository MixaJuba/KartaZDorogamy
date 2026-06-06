# Mobile GPS workflow для пошуку незаконних рубок

Ціль: у полі бачити своє GPS-місце + усі відомі дороги/стежки/тропи + окремо candidates, яких може не бути в OSM.

## Найпростіший варіант: OsmAnd

Підходить для навігації офлайн.

1. Встановити OsmAnd.
2. Завантажити офлайн-карту Рівненської області/України.
3. Скопіювати на телефон KML з папки `mobile/exports`.
4. В OsmAnd: `My Places` / `Мої місця` -> `Tracks` -> import KML/GPX.
5. Увімкнути потрібні шари:
   - `tracks_forest_field_roads.kml` - головний шар для лісових/польових доріг;
   - `paths_trails_footways.kml` - стежки/тропи;
   - `priority_field_check.kml` - все, що варто перевіряти в полі;
   - `all_osm_roads_tracks_paths.kml` - повний OSM baseline, може бути шумним.
6. Увімкнути GPS. Твоя позиція буде поверх імпортованих ліній.

### Чи буде видно на будь-якій відстані?

Так, якщо KML/GeoJSON імпортований у телефон, він не залежить від інтернету і буде доступний по всій території шару. Але є нюанси:

- на дуже малому zoom OsmAnd може спрощувати/ховати частину деталей, щоб не перевантажити екран;
- коли наблизишся до місця, лінії знову стають детальними;
- для району краще імпортувати `inside_priority_field_check.kml`, бо він відфільтрований по історичній межі району;
- `raion_priority_field_check.kml` лишається як ширший буфер навколо району;
- якщо телефон слабкий, починай з `inside_tracks_forest_field_roads.kml` і `inside_paths_trails_footways.kml` окремо.

## Супутниковий шар на телефоні

### OsmAnd

OsmAnd може показувати онлайн raster/tiles як overlay/underlay, але це залежить від версії і налаштувань:

1. Увімкнути Online maps / Map source.
2. Вибрати супутникову підкладку, якщо вона доступна у твоїй збірці/плагінах.
3. Зробити її `Underlay`, а наші KML tracks залишити поверх.
4. Для офлайн-поля заздалегідь закешувати потрібні тайли або мати інтернет.

Якщо супутниковий underlay у твоєму OsmAnd не працює, використовуй QField.

### QField

Найкращий варіант для “супутник + GPS + наші лінії + фото”:

1. У QGIS на комп'ютері додати супутникову XYZ-підкладку або локальний MBTiles.
2. Додати наші `inside_*.geojson`.
3. Експортувати проект через QFieldSync.
4. У QField на телефоні ти бачиш:
   - GPS позицію;
   - супутниковий шар;
   - tracks/paths/candidates;
   - можеш ставити точки, фото і нотатки.

### Google Earth mobile

Працює дуже просто для KML + супутник, але слабше для системної польової роботи:

1. Відкрити KML у Google Earth.
2. Увімкнути GPS.
3. Дивитися лінії поверх супутникової підкладки.

## Найкращий польовий варіант: QField

Підходить, якщо треба збирати докази: точки, фото, нотатки, confidence.

1. На комп'ютері відкрити QGIS.
2. Додати:
   - `data/osm_berezne_roads_tracks.geojson`;
   - `data/bereznivskyi_inside_boundary_all_paths.geojson` для районального покриття в межі;
   - `mobile/exports/priority_field_check.geojson`;
   - `mobile/exports/inside_priority_field_check.geojson`;
   - `mobile/candidate_new_roads_template.geojson`;
   - `mobile/field_survey_points_template.geojson`;
   - супутникову підкладку або Sentinel-2 raster, якщо є.
3. Стилі:
   - OSM roads - білий/сірий;
   - tracks - жовтий;
   - paths - блакитний;
   - candidates/new roads - яскраво-жовтий або червоний;
   - survey points - великі червоні/помаранчеві точки.
4. Встановити QFieldSync plugin.
5. Export project for QField.
6. На телефоні відкрити проект у QField.
7. У полі:
   - GPS показує твою позицію;
   - додаєш точку там, де бачиш слід/дорогу/рубку;
   - додаєш фото;
   - ставиш `confidence`: high / medium / low;
   - пишеш коротку нотатку.

## Google Earth mobile

Підходить для швидкого перегляду KML.

1. Відкрити KML на телефоні.
2. Google Earth покаже лінії поверх супутникової підкладки.
3. GPS-позиція є, але для серйозної польової роботи краще OsmAnd або QField.

## Що саме шукати

Крім “доріг”:

- лісові дороги;
- польові дороги;
- грунтові дороги;
- лісовозні дороги;
- технологічні проїзди;
- колії від техніки;
- просіки;
- під'їзди до вирубок;
- під'їзди до складів деревини;
- під'їзди до водойм;
- нові світлі смуги після вирубок;
- тимчасові об'їзди;
- розворотні майданчики;
- темні/світлі плями складування деревини;
- місця, де дорога раптово заходить у ліс і закінчується біля вирубки.

## Польові атрибути для доказовості

Для кожного об'єкта:

- `object_type`: track / trail / clearing / logging_site / wood_storage / vehicle_ruts;
- `osm_present`: yes / no / partial;
- `confidence`: high / medium / low;
- `access`: open / blocked / unknown;
- `freshness`: fresh / old / unknown;
- `evidence`: OSM / Sentinel / Planet / field / photo;
- `notes`: коротко що видно.

## Важливе

OSM-шари показують те, що вже нанесено. Твоє найцінніше завдання - знайти те, чого там немає: нові або приховані під'їзди, колії, просіки, тимчасові лісовозні дороги.

## Готові райональні файли

Для Березнівського району по історичній межі:

- `mobile/exports/inside_tracks_forest_field_roads.kml` - 1227 features, колії/track у межі.
- `mobile/exports/inside_paths_trails_footways.kml` - 399 features, стежки/тропи у межі.
- `mobile/exports/inside_priority_field_check.kml` - 1626 features, найкращий польовий компроміс.
- `mobile/exports/inside_all_osm_roads_tracks_paths.kml` - 3282 features, повний шар у межі.

Ширший буфер навколо району:

- `mobile/exports/raion_tracks_forest_field_roads.kml` - 4202 features.
- `mobile/exports/raion_paths_trails_footways.kml` - 1323 features.
- `mobile/exports/raion_priority_field_check.kml` - 5534 features.
- `mobile/exports/raion_all_osm_roads_tracks_paths.kml` - 13380 features, повний шумний шар.
- `mobile/candidate_new_roads_template.geojson` - шаблон для нових підозрілих доріг.
- `mobile/field_survey_points_template.geojson` - шаблон для точок/фото/нотаток.
