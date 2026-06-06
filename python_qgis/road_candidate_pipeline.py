"""
Prototype Python/QGIS workflow for PlanetScope road/track candidates.

Input raster assumptions:
- 4-band Surface Reflectance or ARPS raster.
- Default band order: blue, green, red, nir.
- Optional UDM2 raster with Planet UDM2.1 band order:
  1 clear, 2 snow, 3 cloud shadow, 4 haze, 5 heavy haze compatibility,
  6 cloud, 7 confidence, 8 unusable pixels.

This is a practical starting point, not a universal road detector.
"""

from __future__ import annotations

import argparse
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import rasterio
from rasterio import features
from scipy import ndimage as ndi
from shapely.geometry import shape
import fiona
from skimage import exposure, feature, filters, measure, morphology


@dataclass
class Thresholds:
    ndvi_max: float = 0.25
    ndwi_max: float = 0.15
    msavi2_max: float = 0.28
    min_brightness: float = 0.035
    canny_sigma: float = 1.5
    gaussian_small: float = 2.0
    gaussian_large: float = 6.0
    min_length_m: float = 45.0
    min_width_px: int = 1
    min_area_px: int = 8
    min_elongation: float = 3.0


PRESETS = {
    "conservative": Thresholds(0.18, 0.10, 0.22, 0.045, 1.8, 2, 6, 60, 2, 12, 4.0),
    "balanced": Thresholds(),
    "aggressive": Thresholds(0.32, 0.20, 0.36, 0.025, 1.2, 2, 6, 30, 1, 5, 2.2),
}


def safe_index(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    denom = a + b
    return np.divide(a - b, denom, out=np.zeros_like(a, dtype="float32"), where=denom != 0)


def msavi2(nir: np.ndarray, red: np.ndarray) -> np.ndarray:
    v = 2 * nir + 1
    return (v - np.sqrt(np.maximum(0, v * v - 8 * (nir - red)))) / 2


def savi(nir: np.ndarray, red: np.ndarray, L: float = 0.5) -> np.ndarray:
    return ((nir - red) / (nir + red + L)) * (1 + L)


def read_planetscope(path: Path, band_order: tuple[int, int, int, int]):
    with rasterio.open(path) as src:
        blue = src.read(band_order[0]).astype("float32")
        green = src.read(band_order[1]).astype("float32")
        red = src.read(band_order[2]).astype("float32")
        nir = src.read(band_order[3]).astype("float32")
        profile = src.profile.copy()
        transform = src.transform
        crs = src.crs
        nodata = np.zeros(blue.shape, dtype=bool)
        for band in (blue, green, red, nir):
            nodata |= band == 0

    # Common SR scale is 0-10000. If values look scaled, convert to 0-1.
    if np.nanpercentile(red[~nodata], 98) > 2:
        blue /= 10000.0
        green /= 10000.0
        red /= 10000.0
        nir /= 10000.0

    return blue, green, red, nir, nodata, profile, transform, crs


def read_udm2_mask(path: Path, shape_: tuple[int, int]) -> np.ndarray:
    with rasterio.open(path) as src:
        clear = src.read(1).astype(bool)
        snow = src.read(2).astype(bool)
        shadow = src.read(3).astype(bool)
        haze = src.read(4).astype(bool)
        cloud = src.read(6).astype(bool)
        unusable = src.read(8) > 0

    if clear.shape != shape_:
        raise ValueError("UDM2 dimensions do not match the imagery raster.")

    return clear & ~snow & ~shadow & ~haze & ~cloud & ~unusable


def build_candidate_mask(blue, green, red, nir, nodata, usable, t: Thresholds):
    ndvi = safe_index(nir, red)
    ndwi = safe_index(green, nir)
    msavi = msavi2(nir, red)
    savi_value = savi(nir, red)
    brightness = (red + green + blue) / 3

    low_vegetation = (ndvi <= t.ndvi_max) & (msavi <= t.msavi2_max) & (savi_value <= t.msavi2_max + 0.03)
    not_water = ndwi <= t.ndwi_max
    not_shadow = brightness >= t.min_brightness
    bare_soil_like = (red >= blue * 0.75) & (green >= blue * 0.65)

    return low_vegetation & not_water & not_shadow & bare_soil_like & ~nodata & usable


def texture_mask(green, candidate, t: Thresholds):
    if not np.any(candidate):
        return np.zeros(candidate.shape, dtype=bool)

    green_norm = exposure.rescale_intensity(green, out_range=(0, 1))
    edges = feature.canny(green_norm, sigma=t.canny_sigma)
    blur_small = filters.gaussian(edges.astype("float32"), sigma=t.gaussian_small)
    blur_large = filters.gaussian(edges.astype("float32"), sigma=t.gaussian_large)
    high_pass = np.maximum(0, blur_small - blur_large)

    texture = (blur_small > np.percentile(blur_small[candidate], 55)) | (
        high_pass > np.percentile(high_pass[candidate], 65)
    )
    return texture & candidate


def morphology_filter(mask: np.ndarray, t: Thresholds) -> np.ndarray:
    cleaned = morphology.remove_small_objects(mask.astype(bool), min_size=t.min_area_px)
    cleaned = morphology.binary_closing(cleaned, morphology.disk(1))
    cleaned = morphology.binary_opening(cleaned, morphology.disk(1))
    return cleaned


def component_filter(mask: np.ndarray, pixel_size_m: float, t: Thresholds):
    labels = measure.label(mask, connectivity=2)
    keep = np.zeros(mask.shape, dtype=bool)
    confidence = np.zeros(mask.shape, dtype=np.uint8)

    for region in measure.regionprops(labels):
        length_m = region.major_axis_length * pixel_size_m
        width_px = max(1.0, region.minor_axis_length)
        elongation = region.major_axis_length / width_px

        if length_m < t.min_length_m:
            continue
        if width_px < t.min_width_px:
            continue
        if elongation < t.min_elongation:
            continue

        coords = tuple(region.coords.T)
        keep[coords] = True
        if elongation >= t.min_elongation * 1.8 and length_m >= t.min_length_m * 1.5:
            confidence[coords] = 3
        elif elongation >= t.min_elongation * 1.25:
            confidence[coords] = 2
        else:
            confidence[coords] = 1

    skeleton = morphology.skeletonize(keep)
    return keep, skeleton, confidence


def write_raster(path: Path, array: np.ndarray, profile: dict, dtype: str = "uint8"):
    out_profile = profile.copy()
    out_profile.update(count=1, dtype=dtype, nodata=0, compress="lzw")
    with rasterio.open(path, "w", **out_profile) as dst:
        dst.write(array.astype(dtype), 1)


def write_vectors(path: Path, mask: np.ndarray, confidence: np.ndarray, transform, crs):
    schema = {
        "geometry": "Polygon",
        "properties": {"confidence": "str"},
    }
    class_names = {1: "low", 2: "medium", 3: "high"}

    with fiona.open(path, "w", driver="GPKG", crs=crs, schema=schema, layer="road_candidates") as dst:
        for geom, value in features.shapes(mask.astype("uint8"), mask=mask, connectivity=8, transform=transform):
            if value != 1:
                continue
            geom_shape = shape(geom)
            if geom_shape.is_empty:
                continue
            rows, cols = features.geometry_mask(
                [geom_shape], out_shape=mask.shape, transform=transform, invert=True
            ).nonzero()
            conf_value = int(np.max(confidence[rows, cols])) if len(rows) else 1
            dst.write({
                "geometry": geom,
                "properties": {"confidence": class_names.get(conf_value, "low")},
            })


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("input", type=Path, help="PlanetScope ARPS-SR or SR raster")
    parser.add_argument("--udm2", type=Path, help="Optional UDM2 raster")
    parser.add_argument("--preset", choices=PRESETS.keys(), default="balanced")
    parser.add_argument("--band-order", default="1,2,3,4", help="blue,green,red,nir band numbers")
    parser.add_argument("--pixel-size", type=float, default=3.0)
    parser.add_argument("--out-prefix", type=Path, default=Path("road_candidates"))
    args = parser.parse_args()

    band_order = tuple(int(x) for x in args.band_order.split(","))
    if len(band_order) != 4:
        raise ValueError("--band-order must contain 4 band numbers: blue,green,red,nir")

    t = PRESETS[args.preset]
    blue, green, red, nir, nodata, profile, transform, crs = read_planetscope(args.input, band_order)
    usable = np.ones(nodata.shape, dtype=bool)
    if args.udm2:
        usable = read_udm2_mask(args.udm2, nodata.shape)

    candidate = build_candidate_mask(blue, green, red, nir, nodata, usable, t)
    textured = texture_mask(green, candidate, t)
    cleaned = morphology_filter(textured, t)
    polygons, skeleton, confidence = component_filter(cleaned, args.pixel_size, t)

    write_raster(args.out_prefix.with_suffix(".candidate_mask.tif"), polygons.astype("uint8"), profile)
    write_raster(args.out_prefix.with_suffix(".skeleton.tif"), skeleton.astype("uint8"), profile)
    write_raster(args.out_prefix.with_suffix(".confidence.tif"), confidence, profile)
    write_vectors(args.out_prefix.with_suffix(".gpkg"), polygons, confidence, transform, crs)


if __name__ == "__main__":
    main()
