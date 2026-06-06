//VERSION=3
// PlanetScope RGB+NIR
// C. Semi-transparent Yellow Overlay over muted true color.
// Change PRESET to: "conservative", "balanced", or "aggressive".

var PRESET = "balanced";

var THRESHOLDS = {
  conservative: { ndviMax: 0.18, ndwiMax: 0.10, msavi2Max: 0.22, minBrightness: 0.045, overlay: 0.55 },
  balanced:     { ndviMax: 0.25, ndwiMax: 0.15, msavi2Max: 0.28, minBrightness: 0.035, overlay: 0.62 },
  aggressive:   { ndviMax: 0.32, ndwiMax: 0.20, msavi2Max: 0.36, minBrightness: 0.025, overlay: 0.70 }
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

function isCandidate(sample, t) {
  var ndvi = safeIndex(sample.nir, sample.red);
  var ndwi = safeIndex(sample.green, sample.nir);
  var saviValue = savi(sample.nir, sample.red);
  var msaviValue = msavi2(sample.nir, sample.red);
  var brightness = (sample.red + sample.green + sample.blue) / 3;
  var bareSoilLike = sample.red >= sample.blue * 0.75 && sample.green >= sample.blue * 0.65;

  return ndvi <= t.ndviMax &&
    ndwi <= t.ndwiMax &&
    saviValue <= (t.msavi2Max + 0.03) &&
    msaviValue <= t.msavi2Max &&
    brightness >= t.minBrightness &&
    bareSoilLike;
}

function mutedRgb(sample) {
  var gain = 2.5;
  return [
    clamp(gain * sample.red - 0.04, 0, 1) * 0.50,
    clamp(gain * sample.green - 0.04, 0, 1) * 0.50,
    clamp(gain * sample.blue - 0.04, 0, 1) * 0.50
  ];
}

function blend(base, overlay, alpha) {
  return base * (1 - alpha) + overlay * alpha;
}

function evaluatePixel(sample) {
  if (sample.dataMask === 0) {
    return [0, 0, 0, 0];
  }

  var t = THRESHOLDS[PRESET];
  var bg = mutedRgb(sample);

  if (isCandidate(sample, t)) {
    return [
      blend(bg[0], 1.0, t.overlay),
      blend(bg[1], 1.0, t.overlay),
      blend(bg[2], 0.0, t.overlay),
      sample.dataMask
    ];
  }

  return [bg[0], bg[1], bg[2], sample.dataMask];
}

