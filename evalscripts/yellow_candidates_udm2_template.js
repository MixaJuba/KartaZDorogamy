//VERSION=3
// Optional QA/UDM2 mask template.
//
// Use this only if the selected Planet collection exposes these mask bands
// directly to Evalscript. In many workflows UDM2 is an asset handled in
// Data API / Orders API / Python / QGIS, not a Browser Evalscript band.
//
// Expected mask semantics:
// clear: 1 means clear.
// cloud, shadow, snow: 1 means masked class is present.

var PRESET = "balanced";

var THRESHOLDS = {
  conservative: { ndviMax: 0.18, ndwiMax: 0.10, msavi2Max: 0.22, minBrightness: 0.045 },
  balanced:     { ndviMax: 0.25, ndwiMax: 0.15, msavi2Max: 0.28, minBrightness: 0.035 },
  aggressive:   { ndviMax: 0.32, ndwiMax: 0.20, msavi2Max: 0.36, minBrightness: 0.025 }
};

function setup() {
  return {
    input: [
      "red", "green", "blue", "nir", "dataMask",
      "clear", "cloud", "shadow", "snow"
    ],
    output: { bands: 4 }
  };
}

function clamp(x, lo, hi) {
  return Math.max(lo, Math.min(hi, x));
}

function safeIndex(a, b) {
  return (a + b) !== 0 ? (a - b) / (a + b) : 0;
}

function msavi2(nir, red) {
  var v = (2 * nir + 1);
  return (v - Math.sqrt(Math.max(0, v * v - 8 * (nir - red)))) / 2;
}

function usable(sample) {
  if (sample.dataMask === 0) return false;
  if (sample.clear !== undefined && sample.clear !== 1) return false;
  if (sample.cloud !== undefined && sample.cloud === 1) return false;
  if (sample.shadow !== undefined && sample.shadow === 1) return false;
  if (sample.snow !== undefined && sample.snow === 1) return false;
  return true;
}

function candidate(sample, t) {
  var ndvi = safeIndex(sample.nir, sample.red);
  var ndwi = safeIndex(sample.green, sample.nir);
  var msavi = msavi2(sample.nir, sample.red);
  var brightness = (sample.red + sample.green + sample.blue) / 3;

  return ndvi <= t.ndviMax &&
    ndwi <= t.ndwiMax &&
    msavi <= t.msavi2Max &&
    brightness >= t.minBrightness;
}

function evaluatePixel(sample) {
  if (!usable(sample)) {
    return [0, 0, 0, 0];
  }

  var bg = [
    clamp(2.4 * sample.red - 0.04, 0, 1) * 0.42,
    clamp(2.4 * sample.green - 0.04, 0, 1) * 0.42,
    clamp(2.4 * sample.blue - 0.04, 0, 1) * 0.42
  ];

  if (candidate(sample, THRESHOLDS[PRESET])) {
    return [1.0, 1.0, 0.0, sample.dataMask];
  }

  return [bg[0], bg[1], bg[2], sample.dataMask];
}

