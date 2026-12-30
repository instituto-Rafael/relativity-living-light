# Semiconductor City FFT — RLL adapter v1

This directory is an image-analysis adapter for semiconductor micrographs. It
does not alter a wafer, infer a processor netlist, or prove that a gate,
diode, transistor, cache, buffer, or core was reconfigured.

## What the FFT measures

For a grayscale image `I(x,y)`, the producer computes the 2-D discrete Fourier
transform after removing the mean gray level and reports the power
`|F(u,v)|²`. The output can reveal:

- repeated contact/gate pitches as spectral peaks;
- line orientation as anisotropy or paired peaks;
- broad roughness or texture as a radial power distribution;
- image differences between a registered “before” and “after” pair.

The frequency is in cycles/pixel. It becomes cycles/nm only when
`--pixel-size-nm` comes from a documented calibration. An FFT of a static
micrograph does not show electron velocity, current, charge density, or
carrier direction. The electron is a physical carrier; image contrast is only
an indirect observation of structure or material response.

## Input and output

The standard-library reader accepts non-interlaced 8-bit PNG and PGM/PPM.
JPEG/TIFF can use an optional Pillow installation, and the reader is written to
the receipt. The original bytes are hashed before cropping/resampling.

```bash
python tools/semiconductor_city_fft/semiconductor_city_fft.py \
  --input /path/to/micrograph.png \
  --output-dir results/semiconductor_city_fft_v1/gate_roi \
  --size 256 \
  --roi 100,80,900,900 \
  --pixel-size-nm 2.0 \
  --label gate_contact_roi
```

For a visual comparison of two registered images:

```bash
python tools/semiconductor_city_fft/semiconductor_city_fft.py \
  --before /path/to/before.png \
  --after /path/to/after.png \
  --output-dir results/semiconductor_city_fft_v1/before_after \
  --size 256 \
  --pixel-size-nm 2.0
```

For a directory of inputs, each image receives its own output directory and
the parent directory receives `batch_manifest.json`:

```bash
python tools/semiconductor_city_fft/semiconductor_city_fft.py \
  --input-dir data/semiconductor_city_fft/inputs \
  --output-dir results/semiconductor_city_fft_v1/batch \
  --size 256 \
  --pixel-size-nm 2.0
```

Each run emits `analysis.json` or `comparison.json`, normalized input images,
and a log-scaled FFT image. `claim_allowed` is always `false`. The before/after
mode is explicitly `SCREENING_ONLY_IMAGE_CHANGE_NOT_CIRCUIT_TOPOLOGY`.

## Evidence boundary

The pipeline is suitable for a reproducible first pass over an image supplied
with provenance. It is not a transistor classifier. A physical edit claim
would still require calibrated image registration, the process/edit log,
continuity and I–V measurements, and an independent electrical readback.

For the user’s “cidade de luz” model, the safe mapping is:

| Visual object | What this producer can report | What it cannot establish alone |
|---|---|---|
| metal line/contact | contrast, pitch, orientation | metal identity or continuity |
| gate-like stripe | periodicity and local texture | gate voltage or channel control |
| diode-like junction | boundary/texture candidate | rectification or carrier flow |
| transistor cross-section | layered spatial pattern | working transistor or netlist |
| before/after pair | registered image delta | circuit reconfiguration |

Use `docs/figures/semiconductor_city_of_light_schematic.svg` only as an
educational schematic. It is not a micrograph and contains no measured device.
