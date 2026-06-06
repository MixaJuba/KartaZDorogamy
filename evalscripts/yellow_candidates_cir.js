//VERSION=3
// PlanetScope RGB+NIR
// B. Yellow Candidate Layer over CIR / False Color background.
// Change PRESET to: "conservative", "balanced", or "aggressive".

var PRESET = "balanced";

var THRESHOLDS = {
  conservative: { ndviMax: 0.18, ndwiMax: 0.10, msavi2Max: 0.22, minBrightness: 0.045 },
  balanced:     { ndviMax: 0.25, ndwiMax: 0.15, msavi2Max: 0.28, minBrightness: 0.035 },
  aggressive:   { ndviMax: 0.32, ndwiMax: 0.20, msavi2Max: 0.36, minBrightness: 0.025 }
};

function setup() {
  return {
    input: ["red", "green", "blue", "nir", "dataMask"],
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

function candidate(sample, t) {
  var ndvi = safeIndex(sample.nir, sample.red);
  var ndwi = safeIndex(sample.green, sample.nir);
  var msavi = msavi2(sample.nir, sample.red);
  var brightness = (sample.red + sample.green + sample.blue) / 3;
  var bareSoilLike = sample.red >= sample.blue * 0.7 && sample.green >= sample.blue * 0.6;

  return ndvi <= t.ndviMax &&
    ndwi <= t.ndwiMax &&
    msavi <= t.msavi2Max &&
    brightness >= t.minBrightness &&
    bareSoilLike;
}

function cirBackground(sample) {
  var gain = 2.2;
  return [
    clamp(gain * sample.nir - 0.03, 0, 1) * 0.55,
    clamp(gain * sample.red - 0.03, 0, 1) * 0.52,
    clamp(gain * sample.green - 0.03, 0, 1) * 0.48
  ];
}

function evaluatePixel(sample) {
  if (sample.dataMask === 0) {
    return [0, 0, 0, 0];
  }

  var t = THRESHOLDS[PRESET];
  if (candidate(sample, t)) {
    return [1.0, 1.0, 0.0, sample.dataMask];
  }

  var bg = cirBackground(sample);
  return [bg[0], bg[1], bg[2], sample.dataMask];
}

