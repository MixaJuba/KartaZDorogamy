//VERSION=3
// PlanetScope RGB+NIR
// D. Aggressive Detection Variant.
// It intentionally catches more candidates and more noise.
// PRESET can still be changed, but default is "aggressive".

var PRESET = "aggressive";

var THRESHOLDS = {
  conservative: { ndviMax: 0.18, ndwiMax: 0.10, msavi2Max: 0.22, minBrightness: 0.040, yellowAlpha: 1.0 },
  balanced:     { ndviMax: 0.25, ndwiMax: 0.15, msavi2Max: 0.28, minBrightness: 0.030, yellowAlpha: 1.0 },
  aggressive:   { ndviMax: 0.34, ndwiMax: 0.22, msavi2Max: 0.38, minBrightness: 0.018, yellowAlpha: 1.0 }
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

function vari(red, green, blue) {
  return (green + red - blue) !== 0 ? (green - red) / (green + red - blue) : 0;
}

function tgi(red, green, blue) {
  return -0.5 * (190 * (red - green) - 120 * (red - blue));
}

function isAggressiveCandidate(sample, t) {
  var ndvi = safeIndex(sample.nir, sample.red);
  var ndwi = safeIndex(sample.green, sample.nir);
  var msavi = msavi2(sample.nir, sample.red);
  var brightness = (sample.red + sample.green + sample.blue) / 3;
  var variValue = vari(sample.red, sample.green, sample.blue);
  var tgiValue = tgi(sample.red, sample.green, sample.blue);

  var lowVegetation = ndvi <= t.ndviMax || msavi <= t.msavi2Max;
  var notWater = ndwi <= t.ndwiMax;
  var notShadow = brightness >= t.minBrightness;
  var weakGreenSignal = variValue < 0.18 || tgiValue < 0.08;

  return lowVegetation && notWater && notShadow && weakGreenSignal;
}

function darkBackground(sample) {
  var gain = 2.6;
  return [
    clamp(gain * sample.red - 0.05, 0, 1) * 0.34,
    clamp(gain * sample.green - 0.05, 0, 1) * 0.34,
    clamp(gain * sample.blue - 0.05, 0, 1) * 0.34
  ];
}

function evaluatePixel(sample) {
  if (sample.dataMask === 0) {
    return [0, 0, 0, 0];
  }

  var t = THRESHOLDS[PRESET];
  if (isAggressiveCandidate(sample, t)) {
    return [1.0, 0.95, 0.0, sample.dataMask * t.yellowAlpha];
  }

  var bg = darkBackground(sample);
  return [bg[0], bg[1], bg[2], sample.dataMask];
}

