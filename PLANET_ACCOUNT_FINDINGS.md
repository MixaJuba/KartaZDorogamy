# Planet account / UI findings

Дата live-перевірки: 2026-06-06.

Це не документаційна довідка, а фактично побачений стан Planet Insights Platform у поточному акаунті. Облікові дані, паролі та API keys не зберігались.

## Поточна AOI

- Відкрита область біля Березного, Рівненська область.
- URL під час перевірки: `https://insights.planet.com/data/mosaics/?z=12.08&center=26.83605,51.01190`.
- UI показував центр/курсор близько `50.98 N, 26.60 E`, zoom `12.08`, приблизно `22.70 m/px`.
- На мапі видно базову підкладку з дорогами/лісовими масивами, але це не означає наявність замовних Planet products для AOI.

## Mosaics

У `Data > Mosaics` для поточної області:

- `All Mosaics`: `No mosaics were found`.
- Спроба перейти на `Series` не дала окремого списку series; UI лишався фактично без знайдених mosaics.

Висновок: у поточному акаунті/конфігурації не видно доступних mosaics для Березного через панель `Data > Mosaics`.

## Data collections

У `Data collections > PLANET`:

- показано `No Planet collections`;
- є посилання/кнопка `Upgrade`.

Практичний висновок: повноцінні Planet collections у поточному акаунті не підключені. Для реальної роботи по Березнівській AOI потрібен інший entitlement/план або дані через окремий contract/order.

## Planet Sandbox Data

У `Data collections > PLANET SANDBOX DATA` видно 15 read-only collections. Корисні для нашого workflow:

- `Analysis-Ready PlanetScope Sandbox Data v1.0.1`
- `Planet Sandbox Data - PlanetScope`
- `Planet Sandbox Data - Planet Monthly Mosaics`
- `Planet Sandbox Data - Planet Monthly Roads and Buildings`
- `Planet Sandbox Data - SkySat`
- додаткові Planetary Variables: LST, SWC, Forest Carbon Diligence/Monitoring.

Ці collections read-only і sandbox. Вони корисні для тренування workflow, перевірки layer IDs і стилізації, але не доводять покриття Березного.

## Road / Building sandbox collection

Collection:

- Name: `Planet Sandbox Data - Planet Monthly Roads and Buildings`
- Type: `BYOC`
- Read-only: так
- Location: `AWS EU (Frankfurt)`
- Created: `2024-04-25 - 22:26 UTC`
- Data availability: `2021-01-01 - 00:00 -> 2023-03-01 - 00:00`
- Bands:
  - `alpha`
  - `buildings`
  - `confidence`
  - `roads`

Visualization layers у configuration `Planet Sandbox Data`:

- `Roads and buildings` / layer ID `SANDBOX-ROADS-BUILDINGS`
- `Buildings` / layer ID `SANDBOX-BUILDINGS`
- `Roads` / layer ID `SANDBOX-ROADS`

Практичне використання: цей sandbox layer можна використати як приклад для стилізації, overlay і raster-to-vector workflow. Для Березного він не є доказом доступності Road Detection.

## Monthly mosaics sandbox collection

Collection:

- Name: `Planet Sandbox Data - Planet Monthly Mosaics`
- Read-only: так
- має 8 visualization layers у configuration `Planet Sandbox Data`.

Layer IDs, побачені в UI:

- `True color` / `SANDBOX-PLANET-MOSAICS-TRUE-COLOR`
- `True Color UDM2 Transparency` / `SANDBOX-PLANET-MOSAICS-TRUE-COLOR-UDM2-TRANSPARENCY`
- `False color` / `SANDBOX-PLANET-MOSAICS-FALSE-COLOUR`
- `NDVI` / `SANDBOX-PLANET-MOSAICS-NDVI`
- `NDWI` / `SANDBOX-PLANET-MOSAICS-NDWI`
- `Pixel Provenance` / `SANDBOX-PLANET-MOSAICS-PIXEL-PROVENANCE`
- `UDM2 Confidence` / `SANDBOX-PLANET-MOSAICS-UDM-CONFIDENCE`
- `UDM2 Mask Classification` / `SANDBOX-PLANET-MOSAICS-UDM-MASK-CLASSIFICATION`

Практичне використання: це підтверджує, що Planet configuration pattern підтримує ті самі типи шарів, які потрібні для workflow: RGB, False Color, NDVI, NDWI, Pixel Provenance і UDM2. Але це sandbox-шари, не покриття Березного.

## ARPS sandbox layers

У configuration `Planet Sandbox Data` для `Analysis-Ready PlanetScope Sandbox Data v1.0.1` видно:

- `True color (Cloud masked)` / `SANDBOX-ANALYSIS-READY-PLANETSCOPE-TRUE-COLOUR-CLOUD-MASKED`
- `True color` / `SANDBOX-ANALYSIS-READY-PLANETSCOPE-TRUE-COLOUR`
- `Cloud Classification` / `SANDBOX-ANALYSIS-READY-PLANETSCOPE-CLOUD-CLASSIFICATION`
- `False color` / `SANDBOX-ANALYSIS-READY-PLANETSCOPE-FALSE-COLOUR`
- `NDVI` / `SANDBOX-ANALYSIS-READY-PLANETSCOPE-NDVI`

## Operational conclusion

Для реального Березного зараз є два чесні шляхи:

1. Якщо потрібна саме Planet-аналітика: отримати/увімкнути entitlement для PlanetScope/ARPS/Mosaics/Road Detection по Україні, потім повторити цей workflow уже не в sandbox.
2. Якщо треба рухатися без Planet entitlement: використати open data як fallback (`Sentinel-2`, `Landsat`, OSM, можливо Maxar/ESRI/Google для візуального контролю), а Planet Evalscript/QGIS логіку лишити як шаблон для моменту, коли дані будуть доступні.

Не виконано і не слід виконувати без окремого підтвердження:

- Orders API;
- Subscriptions;
- Tasking;
- downloads великого обсягу;
- clone configuration, якщо це потрібно для streaming/OGC і може створити нові об'єкти в акаунті.

