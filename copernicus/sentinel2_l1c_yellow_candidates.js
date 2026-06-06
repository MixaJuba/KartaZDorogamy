//VERSION=3
// Sentinel-2 L1C / Copernicus Browser
// Yellow candidate overlay for wide forest/field roads, clearings, bare soil strips.
//
// Works without SCL classification. Uses dataMask only.
// Best for broad clearings/roads >= 10-20 m. Narrow forest tracks can be invisible at Sentinel-2 scale.

var PRESET = "balanced"; // "conservative", "balanced", "aggressive"

var THRESHOLDS = {
  conservative: { ndviMax: 0.22, ndwiMax: 0.05, bsiMin: -0.05, brightnessMin: 0.05, overlay: 0.55 },
  balanced:     { ndviMax: 0.32, ndwiMax: 0.12, bsiMin: -0.10, brightnessMin: 0.04, overlay: 0.65 },
  aggressive:   { ndviMax: 0.42, ndwiMax: 0.18, bsiMin: -0.18, brightnessMin: 0.03, overlay: 0.75 }
};

function setup() {
  return {
    input: ["B02", "B03", "B04", "B08", "B11", "dataMask"],
    output: { bands: 4 }
  };
}

function clamp(x, lo, hi) {
  return Math.max(lo, Math.min(hi, x));
}

function safeIndex(a, b) {
  return (a + b) !== 0 ? (a - b) / (a + b) : 0;
}

function bsi(sample) {
  var swir = sample.B11;
  var red = sample.B04;
  var nir = sample.B08;
  var blue = sample.B02;
  var denom = swir + red + nir + blue;
  return denom !== 0 ? ((swir + red) - (nir + blue)) / denom : 0;
}

function trueColor(sample) {
  var gain = 2.8;
  return [
    clamp(gain * sample.B04, 0, 1) * 0.50,
    clamp(gain * sample.B03, 0, 1) * 0.50,
    clamp(gain * sample.B02, 0, 1) * 0.50
  ];
}

function blend(base, overlay, alpha) {
  return base * (1 - alpha) + overlay * alpha;
}

function candidate(sample, t) {
  var ndvi = safeIndex(sample.B08, sample.B04);
  var ndwi = safeIndex(sample.B03, sample.B08);
  var bareSoil = bsi(sample);
  var brightness = (sample.B02 + sample.B03 + sample.B04) / 3;
  var notDenseVegetation = ndvi <= t.ndviMax;
  var notWater = ndwi <= t.ndwiMax;
  var soilOrDryVegetation = bareSoil >= t.bsiMin || sample.B04 >= sample.B03 * 0.85;
  var notDeepShadow = brightness >= t.brightnessMin;

  return notDenseVegetation && notWater && soilOrDryVegetation && notDeepShadow;
}

function evaluatePixel(sample) {
  if (sample.dataMask === 0) {
    return [0, 0, 0, 0];
  }

  var bg = trueColor(sample);
  var t = THRESHOLDS[PRESET];

  if (candidate(sample, t)) {
    return [
      blend(bg[0], 1.0, t.overlay),
      blend(bg[1], 1.0, t.overlay),
      blend(bg[2], 0.0, t.overlay),
      sample.dataMask
    ];
  }

  return [bg[0], bg[1], bg[2], sample.dataMask];
}

