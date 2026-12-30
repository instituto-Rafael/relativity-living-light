#!/usr/bin/env python3
"""Deterministic FFT screening for semiconductor micrographs.

This producer measures spatial structure in a supplied image.  It does not
identify a transistor, infer a circuit netlist, or measure electron current.
Those are separate claims requiring calibrated microscopy and/or electrical
measurements.  The original input is hashed before any crop or resampling.

The implementation is stdlib-only for PGM/PPM/PNG input.  JPEG/TIFF input can
be handled by an optional Pillow installation, but the receipt records that
reader explicitly.  Frequencies are cycles/pixel unless a pixel pitch in nm is
provided.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import struct
import zlib
from pathlib import Path
from typing import Iterable, Sequence


TAU = 2.0 * math.pi
DEFAULT_SIZE = 128
SCHEMA = "rll.semiconductor_city_fft.v1"
SUPPORTED_SUFFIXES = {".pgm", ".ppm", ".png", ".jpg", ".jpeg", ".tif", ".tiff"}


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    return sha256_bytes(path.read_bytes())


def _token(data: bytes, pos: int) -> tuple[bytes, int]:
    n = len(data)
    while pos < n:
        while pos < n and data[pos] in b" \t\r\n":
            pos += 1
        if pos < n and data[pos] == ord("#"):
            while pos < n and data[pos] not in b"\r\n":
                pos += 1
            continue
        break
    start = pos
    while pos < n and data[pos] not in b" \t\r\n#":
        pos += 1
    if start == pos:
        raise ValueError("PNM_HEADER_TOKEN_MISSING")
    return data[start:pos], pos


def _payload_start(data: bytes, pos: int) -> int:
    """Consume the header separator without consuming a first pixel byte."""
    if pos >= len(data) or data[pos] not in b" \t\r\n":
        raise ValueError("PNM_HEADER_SEPARATOR_MISSING")
    if data[pos] == 13 and pos + 1 < len(data) and data[pos + 1] == 10:
        return pos + 2
    return pos + 1


def read_pnm(data: bytes) -> tuple[int, int, list[int], str]:
    if not data.startswith((b"P5", b"P6")):
        raise ValueError("PNM_MAGIC_UNSUPPORTED")
    magic = data[:2]
    pos = 2
    width_b, pos = _token(data, pos)
    height_b, pos = _token(data, pos)
    maxval_b, pos = _token(data, pos)
    width = int(width_b)
    height = int(height_b)
    maxval = int(maxval_b)
    if width <= 0 or height <= 0 or maxval <= 0 or maxval > 255:
        raise ValueError("PNM_DIMENSIONS_OR_MAXVAL_INVALID")
    pos = _payload_start(data, pos)
    channels = 1 if magic == b"P5" else 3
    expected = width * height * channels
    payload = data[pos:]
    if len(payload) != expected:
        raise ValueError("PNM_PAYLOAD_LENGTH_INVALID")
    if channels == 1:
        pixels = [round(value * 255 / maxval) for value in payload]
    else:
        pixels = []
        for i in range(0, len(payload), 3):
            r, g, b = payload[i : i + 3]
            pixels.append(round((0.2126 * r + 0.7152 * g + 0.0722 * b) * 255 / maxval))
    return width, height, pixels, "stdlib_pnm"


def _png_unfilter(rows: list[bytes], width: int, bpp: int) -> list[bytes]:
    row_bytes = width * bpp
    output: list[bytes] = []
    previous = bytearray(row_bytes)
    for row in rows:
        if len(row) != row_bytes + 1:
            raise ValueError("PNG_SCANLINE_LENGTH_INVALID")
        kind = row[0]
        source = row[1:]
        current = bytearray(row_bytes)
        for i, value in enumerate(source):
            left = current[i - bpp] if i >= bpp else 0
            up = previous[i]
            up_left = previous[i - bpp] if i >= bpp else 0
            if kind == 0:
                restored = value
            elif kind == 1:
                restored = (value + left) & 255
            elif kind == 2:
                restored = (value + up) & 255
            elif kind == 3:
                restored = (value + ((left + up) // 2)) & 255
            elif kind == 4:
                estimate = left + up - up_left
                pa = abs(estimate - left)
                pb = abs(estimate - up)
                pc = abs(estimate - up_left)
                predictor = left if pa <= pb and pa <= pc else up if pb <= pc else up_left
                restored = (value + predictor) & 255
            else:
                raise ValueError("PNG_FILTER_UNSUPPORTED")
            current[i] = restored
        output.append(bytes(current))
        previous = current
    return output


def read_png(data: bytes) -> tuple[int, int, list[int], str]:
    signature = b"\x89PNG\r\n\x1a\n"
    if not data.startswith(signature):
        raise ValueError("PNG_SIGNATURE_INVALID")
    pos = len(signature)
    width = height = bit_depth = color_type = interlace = None
    idat = bytearray()
    while pos < len(data):
        if pos + 8 > len(data):
            raise ValueError("PNG_CHUNK_HEADER_TRUNCATED")
        length = struct.unpack(">I", data[pos : pos + 4])[0]
        kind = data[pos + 4 : pos + 8]
        start = pos + 8
        end = start + length
        if end + 4 > len(data):
            raise ValueError("PNG_CHUNK_TRUNCATED")
        payload = data[start:end]
        if kind == b"IHDR":
            if len(payload) != 13:
                raise ValueError("PNG_IHDR_INVALID")
            width, height, bit_depth, color_type, compression, filtering, interlace = struct.unpack(
                ">IIBBBBB", payload
            )
            if compression != 0 or filtering != 0:
                raise ValueError("PNG_COMPRESSION_OR_FILTER_METHOD_UNSUPPORTED")
        elif kind == b"IDAT":
            idat.extend(payload)
        elif kind == b"IEND":
            break
        pos = end + 4
    if width is None or height is None or bit_depth != 8 or interlace != 0:
        raise ValueError("PNG_REQUIRES_NONINTERLACED_8BIT")
    if color_type not in (0, 2, 4, 6):
        raise ValueError("PNG_COLOR_TYPE_UNSUPPORTED")
    bpp = {0: 1, 2: 3, 4: 2, 6: 4}[color_type]
    raw = zlib.decompress(bytes(idat))
    row_size = width * bpp + 1
    if len(raw) != height * row_size:
        raise ValueError("PNG_DECOMPRESSED_SIZE_INVALID")
    rows = [raw[i : i + row_size] for i in range(0, len(raw), row_size)]
    restored = _png_unfilter(rows, width, bpp)
    pixels: list[int] = []
    for row in restored:
        if color_type == 0:
            pixels.extend(row)
        elif color_type == 2:
            for i in range(0, len(row), 3):
                r, g, b = row[i : i + 3]
                pixels.append(round(0.2126 * r + 0.7152 * g + 0.0722 * b))
        elif color_type == 4:
            pixels.extend(row[0::2])
        else:
            for i in range(0, len(row), 4):
                r, g, b = row[i : i + 3]
                pixels.append(round(0.2126 * r + 0.7152 * g + 0.0722 * b))
    return width, height, pixels, "stdlib_png"


def read_grayscale(path: Path) -> tuple[int, int, list[int], str]:
    data = path.read_bytes()
    if data.startswith((b"P5", b"P6")):
        return read_pnm(data)
    if data.startswith(b"\x89PNG\r\n\x1a\n"):
        return read_png(data)
    try:
        from PIL import Image  # type: ignore
    except ImportError as exc:
        raise ValueError("IMAGE_FORMAT_UNSUPPORTED_USE_PNG_PGM_PPM_OR_INSTALL_PILLOW") from exc
    with Image.open(path) as image:
        gray = image.convert("L")
        return gray.width, gray.height, list(gray.getdata()), "optional_pillow"


def parse_roi(value: str | None) -> tuple[int, int, int, int] | None:
    if value is None:
        return None
    parts = value.replace("x", ",").split(",")
    if len(parts) != 4:
        raise ValueError("ROI_REQUIRES_X_Y_WIDTH_HEIGHT")
    x, y, width, height = (int(part) for part in parts)
    if width <= 0 or height <= 0:
        raise ValueError("ROI_DIMENSIONS_INVALID")
    return x, y, width, height


def crop_square(
    width: int, height: int, pixels: Sequence[int], roi: tuple[int, int, int, int] | None
) -> tuple[int, list[int], dict[str, int]]:
    if roi is None:
        x, y, rw, rh = 0, 0, width, height
    else:
        x, y, rw, rh = roi
    if x < 0 or y < 0 or x + rw > width or y + rh > height:
        raise ValueError("ROI_OUTSIDE_IMAGE")
    side = min(rw, rh)
    x += (rw - side) // 2
    y += (rh - side) // 2
    cropped = []
    for row in range(side):
        start = (y + row) * width + x
        cropped.extend(pixels[start : start + side])
    return side, cropped, {"x": x, "y": y, "width": side, "height": side}


def resample_square(pixels: Sequence[int], source_size: int, target_size: int) -> list[int]:
    if target_size <= 1 or target_size & (target_size - 1):
        raise ValueError("TARGET_SIZE_MUST_BE_POWER_OF_TWO")
    if source_size == target_size:
        return list(pixels)
    output: list[int] = []
    for ty in range(target_size):
        sy = (ty + 0.5) * source_size / target_size - 0.5
        y0 = max(0, min(source_size - 1, math.floor(sy)))
        y1 = min(source_size - 1, y0 + 1)
        fy = sy - math.floor(sy)
        for tx in range(target_size):
            sx = (tx + 0.5) * source_size / target_size - 0.5
            x0 = max(0, min(source_size - 1, math.floor(sx)))
            x1 = min(source_size - 1, x0 + 1)
            fx = sx - math.floor(sx)
            a = pixels[y0 * source_size + x0]
            b = pixels[y0 * source_size + x1]
            c = pixels[y1 * source_size + x0]
            d = pixels[y1 * source_size + x1]
            value = a * (1 - fx) * (1 - fy) + b * fx * (1 - fy) + c * (1 - fx) * fy + d * fx * fy
            output.append(max(0, min(255, round(value))))
    return output


def fft1(values: Sequence[complex | float]) -> list[complex]:
    n = len(values)
    if n == 0 or n & (n - 1):
        raise ValueError("FFT_NON_POWER_OF_TWO")
    output = [complex(value) for value in values]
    j = 0
    for i in range(1, n):
        bit = n >> 1
        while j & bit:
            j ^= bit
            bit >>= 1
        j ^= bit
        if i < j:
            output[i], output[j] = output[j], output[i]
    length = 2
    while length <= n:
        angle = -TAU / length
        root = complex(math.cos(angle), math.sin(angle))
        for start in range(0, n, length):
            factor = 1 + 0j
            half = length // 2
            for k in range(half):
                even = output[start + k]
                odd = output[start + k + half] * factor
                output[start + k] = even + odd
                output[start + k + half] = even - odd
                factor *= root
        length *= 2
    return output


def fft2_power(pixels: Sequence[int], size: int) -> tuple[list[float], float]:
    if len(pixels) != size * size:
        raise ValueError("FRAME_SIZE_INVALID")
    mean = sum(pixels) / len(pixels)
    rows = [fft1([pixels[y * size + x] - mean for x in range(size)]) for y in range(size)]
    transformed = [[0j] * size for _ in range(size)]
    for x in range(size):
        column = fft1([rows[y][x] for y in range(size)])
        for y, value in enumerate(column):
            transformed[y][x] = value
    power = [abs(transformed[y][x]) ** 2 for y in range(size) for x in range(size)]
    return power, mean


def _frequency(index: int, size: int) -> float:
    return index / size if index <= size // 2 else (index - size) / size


def _normalized_image_entropy(pixels: Sequence[int]) -> float:
    counts = [0] * 256
    for value in pixels:
        counts[value] += 1
    total = len(pixels)
    return -sum((n / total) * math.log2(n / total) for n in counts if n) if total else 0.0


def _edge_density(pixels: Sequence[int], size: int) -> float:
    if size < 2:
        return 0.0
    gradients = []
    for y in range(size - 1):
        for x in range(size - 1):
            p = pixels[y * size + x]
            gradients.append(abs(p - pixels[y * size + x + 1]) + abs(p - pixels[(y + 1) * size + x]))
    if not gradients:
        return 0.0
    threshold = max(8.0, sum(gradients) / len(gradients) * 2.0)
    return sum(value >= threshold for value in gradients) / len(gradients)


def fft_features(power: Sequence[float], size: int, pixel_size_nm: float | None) -> dict[str, object]:
    entries = []
    for y in range(size):
        for x in range(size):
            if x == 0 and y == 0:
                continue
            value = power[y * size + x]
            fx = _frequency(x, size)
            fy = _frequency(y, size)
            entries.append((value, fx, fy, math.hypot(fx, fy)))
    total = sum(item[0] for item in entries)
    if total <= 0:
        return {
            "dc_removed_power": 0.0,
            "fft_power_entropy_bits": 0.0,
            "fft_entropy_normalized": 0.0,
            "dominant_peaks": [],
            "anisotropy": 0.0,
            "frequency_units": "cycles/pixel",
            "calibration": "UNSET",
        }
    probabilities = [item[0] / total for item in entries if item[0] > 0]
    entropy = -sum(p * math.log2(p) for p in probabilities)
    mx = sum(item[0] * item[1] ** 2 for item in entries) / total
    my = sum(item[0] * item[2] ** 2 for item in entries) / total
    mxy = sum(item[0] * item[1] * item[2] for item in entries) / total
    trace = mx + my
    discriminant = math.sqrt(max(0.0, (mx - my) ** 2 + 4 * mxy * mxy))
    eigen_a = (trace + discriminant) / 2
    eigen_b = (trace - discriminant) / 2
    anisotropy = (eigen_a - eigen_b) / trace if trace > 0 else 0.0
    bins = 16
    radial = [0.0] * bins
    max_radius = math.sqrt(0.5 * 0.5 + 0.5 * 0.5)
    for value, _fx, _fy, radius in entries:
        index = min(bins - 1, int(radius / max_radius * bins))
        radial[index] += value / total
    peaks = []
    for value, fx, fy, radius in sorted(entries, reverse=True)[:8]:
        peak = {
            "power_fraction": round(value / total, 12),
            "fx_cycles_per_pixel": round(fx, 9),
            "fy_cycles_per_pixel": round(fy, 9),
            "radius_cycles_per_pixel": round(radius, 9),
        }
        if pixel_size_nm is not None:
            peak["fx_cycles_per_nm"] = round(fx / pixel_size_nm, 12)
            peak["fy_cycles_per_nm"] = round(fy / pixel_size_nm, 12)
            peak["radius_cycles_per_nm"] = round(radius / pixel_size_nm, 12)
        peaks.append(peak)
    result: dict[str, object] = {
        "dc_removed_power": round(total, 6),
        "fft_power_entropy_bits": round(entropy, 9),
        "fft_entropy_normalized": round(entropy / math.log2(len(entries)), 9),
        "dominant_peaks": peaks,
        "anisotropy": round(anisotropy, 9),
        "radial_power_fraction_16_bins": [round(value, 9) for value in radial],
        "frequency_units": "cycles/nm" if pixel_size_nm is not None else "cycles/pixel",
        "calibration": "pixel_pitch_nm" if pixel_size_nm is not None else "UNSET",
    }
    if pixel_size_nm is not None:
        result["pixel_size_nm"] = pixel_size_nm
    return result


def pgm_bytes(pixels: Sequence[int], size: int) -> bytes:
    header = f"P5\n{size} {size}\n255\n".encode("ascii")
    return header + bytes(max(0, min(255, int(value))) for value in pixels)


def _png_chunk(kind: bytes, payload: bytes) -> bytes:
    return struct.pack(">I", len(payload)) + kind + payload + struct.pack(">I", zlib.crc32(kind + payload) & 0xFFFFFFFF)


def png_bytes(pixels: Sequence[int], size: int) -> bytes:
    raw = b"".join(b"\x00" + bytes(pixels[row * size : (row + 1) * size]) for row in range(size))
    header = struct.pack(">IIBBBBB", size, size, 8, 0, 0, 0, 0)
    return b"\x89PNG\r\n\x1a\n" + _png_chunk(b"IHDR", header) + _png_chunk(b"IDAT", zlib.compress(raw, 9)) + _png_chunk(b"IEND", b"")


def log_spectrum(power: Sequence[float], size: int) -> list[int]:
    shifted = []
    for y in range(size):
        for x in range(size):
            shifted.append(power[((y + size // 2) % size) * size + ((x + size // 2) % size)])
    values = [math.log1p(value) for value in shifted]
    low = min(values) if values else 0.0
    high = max(values) if values else 1.0
    scale = 255.0 / (high - low) if high > low else 1.0
    return [round((value - low) * scale) for value in values]


def prepare_image(path: Path, target_size: int, roi: tuple[int, int, int, int] | None) -> tuple[list[int], dict[str, object]]:
    raw = path.read_bytes()
    width, height, pixels, reader = read_grayscale(path)
    source_side, cropped, crop = crop_square(width, height, pixels, roi)
    normalized = resample_square(cropped, source_side, target_size)
    metadata = {
        "path": str(path),
        "source_sha256": sha256_bytes(raw),
        "source_bytes": len(raw),
        "source_width": width,
        "source_height": height,
        "reader": reader,
        "crop_square": crop,
        "target_size": target_size,
        "resampling": "none" if source_side == target_size else "bilinear",
    }
    return normalized, metadata


def analyze_image(
    path: Path,
    outdir: Path,
    target_size: int = DEFAULT_SIZE,
    roi: tuple[int, int, int, int] | None = None,
    pixel_size_nm: float | None = None,
    label: str = "micrograph",
) -> dict[str, object]:
    pixels, source = prepare_image(path, target_size, roi)
    power, mean = fft2_power(pixels, target_size)
    features = fft_features(power, target_size, pixel_size_nm)
    outdir.mkdir(parents=True, exist_ok=True)
    (outdir / "normalized_input.pgm").write_bytes(pgm_bytes(pixels, target_size))
    (outdir / "normalized_input.png").write_bytes(png_bytes(pixels, target_size))
    (outdir / "fft_power_log.pgm").write_bytes(pgm_bytes(log_spectrum(power, target_size), target_size))
    (outdir / "fft_power_log.png").write_bytes(png_bytes(log_spectrum(power, target_size), target_size))
    record: dict[str, object] = {
        "schema": SCHEMA,
        "id": label,
        "kind": "IMAGE_SPATIAL_STRUCTURE_SCREENING",
        "claim_allowed": False,
        "source": source,
        "processed": {
            "mean_gray": round(mean, 9),
            "std_gray": round(math.sqrt(sum((v - mean) ** 2 for v in pixels) / len(pixels)), 9),
            "pixel_entropy_bits": round(_normalized_image_entropy(pixels), 9),
            "edge_density_screening": round(_edge_density(pixels, target_size), 9),
            "fft": features,
        },
        "interpretation": {
            "what_fft_can_show": [
                "repetition or periodicity in image contrast",
                "preferred spatial orientation through anisotropy",
                "scale bands after pixel calibration",
            ],
            "what_fft_cannot_show_alone": [
                "electron velocity or current direction",
                "the identity of a gate, diode, transistor, cache, or core",
                "a valid circuit netlist or a physical reconfiguration",
                "nanometers without a pixel-pitch calibration",
            ],
            "physical_status": "IMAGE_FEATURES_ONLY_UNCALIBRATED_UNLESS_SOURCE_AND_PIXEL_PITCH_ARE_DOCUMENTED",
        },
    }
    (outdir / "analysis.json").write_text(json.dumps(record, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return record


def compare_images(
    before: Path,
    after: Path,
    outdir: Path,
    target_size: int = DEFAULT_SIZE,
    roi: tuple[int, int, int, int] | None = None,
    pixel_size_nm: float | None = None,
) -> dict[str, object]:
    first, first_source = prepare_image(before, target_size, roi)
    second, second_source = prepare_image(after, target_size, roi)
    before_power, _ = fft2_power(first, target_size)
    after_power, _ = fft2_power(second, target_size)
    spatial_delta = [abs(a - b) for a, b in zip(first, second)]
    spectral_delta = [abs(a - b) for a, b in zip(before_power, after_power)]
    denominator = sum(before_power) or 1.0
    outdir.mkdir(parents=True, exist_ok=True)
    (outdir / "before_normalized.pgm").write_bytes(pgm_bytes(first, target_size))
    (outdir / "after_normalized.pgm").write_bytes(pgm_bytes(second, target_size))
    (outdir / "delta_spatial.pgm").write_bytes(pgm_bytes(spatial_delta, target_size))
    (outdir / "delta_fft_power.pgm").write_bytes(pgm_bytes(log_spectrum(spectral_delta, target_size), target_size))
    record = {
        "schema": SCHEMA,
        "kind": "BEFORE_AFTER_IMAGE_CHANGE_SCREENING",
        "claim_allowed": False,
        "before": first_source,
        "after": second_source,
        "delta": {
            "mean_abs_gray_delta": round(sum(spatial_delta) / len(spatial_delta), 9),
            "changed_pixel_fraction_gt_0": round(sum(value > 0 for value in spatial_delta) / len(spatial_delta), 9),
            "spectral_power_l1_normalized_to_before": round(sum(spectral_delta) / denominator, 9),
            "fft_features_of_spatial_delta": fft_features(fft2_power(spatial_delta, target_size)[0], target_size, pixel_size_nm),
        },
        "interpretation": {
            "status": "SCREENING_ONLY_IMAGE_CHANGE_NOT_CIRCUIT_TOPOLOGY",
            "cannot_conclude": [
                "that a metal trace was cut or joined",
                "that a gate was electrically shorted",
                "that cores, buffers, or cache were fused",
                "that electron flow changed",
            ],
            "required_for_physical_reconfiguration_claim": [
                "registered calibrated images with provenance",
                "process step or edit log",
                "electrical continuity and I-V measurements",
                "independent readback of the edited device",
            ],
        },
    }
    (outdir / "comparison.json").write_text(json.dumps(record, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return record


def batch_analyze(
    input_dir: Path,
    outdir: Path,
    target_size: int = DEFAULT_SIZE,
    roi: tuple[int, int, int, int] | None = None,
    pixel_size_nm: float | None = None,
) -> dict[str, object]:
    if not input_dir.is_dir():
        raise ValueError("INPUT_DIR_NOT_FOUND")
    files = sorted(
        path for path in input_dir.rglob("*") if path.is_file() and path.suffix.lower() in SUPPORTED_SUFFIXES
    )
    if not files:
        raise ValueError("INPUT_DIR_HAS_NO_SUPPORTED_IMAGES")
    outdir.mkdir(parents=True, exist_ok=True)
    items: list[dict[str, object]] = []
    for path in files:
        relative = path.relative_to(input_dir)
        destination = outdir / relative.with_suffix("")
        try:
            record = analyze_image(
                path,
                destination,
                target_size=target_size,
                roi=roi,
                pixel_size_nm=pixel_size_nm,
                label=str(relative),
            )
            items.append({"relative_path": str(relative), "status": "PROCESSED", "analysis": record})
        except (OSError, ValueError) as exc:
            items.append(
                {
                    "relative_path": str(relative),
                    "status": "BLOCKED",
                    "error": f"{type(exc).__name__}:{exc}",
                    "claim_allowed": False,
                }
            )
    manifest: dict[str, object] = {
        "schema": SCHEMA,
        "kind": "BATCH_IMAGE_SPATIAL_STRUCTURE_SCREENING",
        "claim_allowed": False,
        "input_dir": str(input_dir),
        "output_dir": str(outdir),
        "files": items,
        "interpretation": "Each item remains an image-feature receipt; no circuit or electron-flow claim is inferred.",
    }
    (outdir / "batch_manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return manifest


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="RLL semiconductor micrograph FFT screening")
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--input", type=Path, help="one image: PGM/PPM/PNG, or optional Pillow format")
    source.add_argument("--input-dir", type=Path, help="directory batch: recursively process supported images")
    source.add_argument("--before", type=Path, help="before image for image-change screening")
    parser.add_argument("--after", type=Path, help="after image; required with --before")
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--size", type=int, default=DEFAULT_SIZE)
    parser.add_argument("--roi", help="x,y,width,height; central square is used")
    parser.add_argument("--pixel-size-nm", type=float)
    parser.add_argument("--label", default="micrograph")
    return parser


def main(argv: Iterable[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    roi = parse_roi(args.roi)
    if args.before is not None:
        if args.after is None:
            raise SystemExit("--after is required with --before")
        record = compare_images(args.before, args.after, args.output_dir, args.size, roi, args.pixel_size_nm)
    elif args.input_dir is not None:
        record = batch_analyze(args.input_dir, args.output_dir, args.size, roi, args.pixel_size_nm)
    else:
        record = analyze_image(args.input, args.output_dir, args.size, roi, args.pixel_size_nm, args.label)
    print(json.dumps({"status": "PASS_SCOPED_IMAGE_FEATURES_ONLY", "schema": SCHEMA, "claim_allowed": False, "kind": record["kind"]}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
