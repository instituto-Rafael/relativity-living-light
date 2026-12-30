# RLL workflow — Semiconductor City FFT v1

## Intent

Provide a bounded image route for examining silicon-device micrographs at the
scale of gates, contacts, junctions, and line arrays while keeping image
features separate from electrical claims and from the cosmology model.

## Dispatch

`micrograph bytes → source hash → reader → calibrated ROI → deterministic FFT → feature receipt → falsifiers`

The implementation is at
`tools/semiconductor_city_fft/semiconductor_city_fft.py`. It is an adapter
under the existing RLL image-forensics direction; it does not replace
`tools/ci/rll_visual_fft_v2.py`, whose glyph experiment has a different scope.

## Physical interpretation

The “light” in this request is interpreted in two distinct ways:

1. **Electron as carrier:** current is a time-dependent electrical quantity.
   A static image does not measure it.
2. **Image as observation:** contrast may arise from geometry, material, beam
   interaction, or electrical/optical response. FFT measures the spatial
   organization of that contrast.

Consequently, a spectral peak can indicate a repeated image scale, not a
60-GHz electrical clock, a cache, a core, or an electron wave speed.

## Falsifiers

- `F01_SOURCE_HASH`: source bytes change between receipt and processing.
- `F02_CALIBRATION`: a nanometer claim is made without a documented pixel
  pitch.
- `F03_REGISTRATION`: before/after images are not aligned or have different
  acquisition settings.
- `F04_MODALITY`: an image-only result is presented as current, voltage,
  carrier direction, or transistor identity.
- `F05_SYNTHETIC`: a generated schematic or test image is presented as a
  physical micrograph.
- `F06_RECONFIGURATION`: an image delta is promoted to a circuit edit without
  continuity, I–V, and independent readback.

## R3

`F_ok`: a stdlib producer, deterministic FFT, input hashing, ROI provenance,
visual outputs, before/after screening, and unit tests are present in the
adapter branch.

`F_gap`: no user-supplied semiconductor micrograph, pixel calibration, device
process metadata, electrical trace, or independent readback was supplied in
this change. No physical gate/diode/transistor identification is claimed.

`F_next`: add a documented micrograph manifest and then process each real ROI;
for electron motion, pair the image with I–V/EBIC/conductive-AFM or another
time/electrical measurement and keep that measurement in a separate receipt.

`claim_allowed=false` remains in force.

## Reference images — not ingested by this change

These links are starting points for a later, separately licensed manifest. They
are not evidence processed by the adapter in this commit:

- [NIST SEM image of an IC sample](https://www.nist.gov/image/sem980jpg),
  described as SiO₂ lines with a 10 nm scale context.
- [NIST SEM image of a silicon nanowire](https://www.nist.gov/image/placingsinglenanowiresnistmakestheconnectionjpg),
  described as a nanowire positioned in an etched trench for a metal/nanowire
  contact-resistance structure.
- [Wikimedia MOSFET cross-section](https://commons.wikimedia.org/wiki/File:Cross-section_of_MOSFET_in_IC.png),
  a schematic reference rather than a measured micrograph; its page records
  the applicable reuse license.

Before copying any external image into the repository, record its URL, source
hash, acquisition date, pixel scale, license, and whether it is a schematic,
SEM, TEM, AFM, or another modality.
