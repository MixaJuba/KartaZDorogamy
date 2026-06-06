//VERSION=3
// PlanetScope RGB+NIR
// A. Yellow Candidate Layer over muted True Color.
// Change PRESET to: "conservative", "balanced", or "aggressive".

var PRESET = "balanced";

var THRESHOLDS = {
  conservative: { ndviMax: 0.18, ndwiMax: 0.10, msavi2Max: 0.22, minBrightness: 0.045, yellowAlpha: 1.0 },
  balanced:     { ndviMax: 0.25, ndwiMax: 0.15, msavi2Max: 0.28, minBrightness: 0.035, yellowAlpha: 1.0 },
  aggressive:   { ndviMax: 0.32, ndwiMax: 0.20, msavi2Max: 0.36, minBrightness: 0.025, yellowAlpha: 1.0 }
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

function savi(nir, red) {
  var L = 0.5;
  return ((nir - red) / (nir + red + L)) * (1 + L);
}

function msavi2(nir, red) {
  var v = (2 * nir + 1);
  return (v - Math.sqrt(Math.max(0, v * v - 8 * (nir - red)))) / 2;
}

function candidateScore(sample, t) {
  var red = sample.red;
  var green = sample.green;
  var blue = sample.blue;
  var nir = sample.nir;

  var ndvi = safeIndex(nir, red);
  var ndwi = safeIndex(green, nir);
  var saviValue = savi(nir, red);
  var msaviValue = msavi2(nir, red);
  var brightness = (red + green + blue) / 3;

  var lowVegetation = ndvi <= t.ndviMax && msaviValue <= t.msavi2Max && saviValue <= (t.msavi2Max + 0.03);
  var notWater = ndwi <= t.ndwiMax;
  var notDeepShadow = brightness >= t.minBrightness;
  var bareSoilLike = red >= blue * 0.75 && green >= blue * 0.65;

  return lowVegetation && notWater && notDeepShadow && bareSoilLike;
}

function mutedTrueColor(sample) {
  var gain = 2.4;
  var dim = 0.42;
  return [
    clamp(gain * sample.red - 0.04, 0, 1) * dim,
    clamp(gain * sample.green - 0.04, 0, 1) * dim,
    clamp(gain * sample.blue - 0.04, 0, 1) * dim
  ];
}

function evaluatePixel(sample) {
  if (sample.dataMask === 0) {
    return [0, 0, 0, 0];
  }

  var t = THRESHOLDS[PRESET];
  if (candidateScore(sample, t)) {
    return [1.0, 1.0, 0.0, sample.dataMask * t.yellowAlpha];
  }

  var bg = mutedTrueColor(sample);
  return [bg[0], bg[1], bg[2], sample.dataMask];
}

