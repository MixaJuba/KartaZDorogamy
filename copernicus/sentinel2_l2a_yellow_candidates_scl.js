//VERSION=3
// Sentinel-2 L2A / Copernicus Browser
// Yellow candidate overlay with SCL masking.
//
// Prefer this over L1C when available because SCL can mask clouds, cloud shadow, water and snow.

var PRESET = "balanced"; // "conservative", "balanced", "aggressive"

var THRESHOLDS = {
  conservative: { ndviMax: 0.22, ndwiMax: 0.05, bsiMin: -0.05, brightnessMin: 0.05, overlay: 0.55 },
  balanced:     { ndviMax: 0.32, ndwiMax: 0.12, bsiMin: -0.10, brightnessMin: 0.04, overlay: 0.65 },
  aggressive:   { ndviMax: 0.42, ndwiMax: 0.18, bsiMin: -0.18, brightnessMin: 0.03, overlay: 0.75 }
};

function setup() {
  return {
    input: ["B02", "B03", "B04", "B08", "B11", "SCL", "dataMask"],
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
  var denom = sample.B11 + sample.B04 + sample.B08 + sample.B02;
  return denom !== 0 ? ((sample.B11 + sample.B04) - (sample.B08 + sample.B02)) / denom : 0;
}

function usable(sample) {
  if (sample.dataMask === 0) return false;
  // SCL values: 3 cloud shadow, 6 water, 8/9 cloud, 10 cirrus, 11 snow/ice.
  if (sample.SCL === 3 || sample.SCL === 6 || sample.SCL === 8 || sample.SCL === 9 || sample.SCL === 10 || sample.SCL === 11) {
    return false;
  }
  return true;
}

function mutedTrueColor(sample) {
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

  return ndvi <= t.ndviMax &&
    ndwi <= t.ndwiMax &&
    (bareSoil >= t.bsiMin || sample.B04 >= sample.B03 * 0.85) &&
    brightness >= t.brightnessMin;
}

function evaluatePixel(sample) {
  if (!usable(sample)) {
    return [0, 0, 0, 0];
  }

  var bg = mutedTrueColor(sample);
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

