//VERSION=3
// Sentinel-2 CIR / false color review layer.
// Use alongside yellow candidates to visually separate vegetation from bare soil and clearings.

function setup() {
  return {
    input: ["B03", "B04", "B08", "dataMask"],
    output: { bands: 4 }
  };
}

function clamp(x) {
  return Math.max(0, Math.min(1, x));
}

function evaluatePixel(sample) {
  if (sample.dataMask === 0) return [0, 0, 0, 0];
  var gain = 2.4;
  return [
    clamp(gain * sample.B08),
    clamp(gain * sample.B04),
    clamp(gain * sample.B03),
    sample.dataMask
  ];
}

