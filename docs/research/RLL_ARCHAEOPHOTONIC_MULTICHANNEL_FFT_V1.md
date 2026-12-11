# RLL Ω — Archaeophotonic multichannel FFT V1

Status: LOCAL_SYNTHETIC_TESTED / REAL_IMAGES_NOT_DOWNLOADED / RESEARCH_ONLY.
claim_allowed=false. No cosmological inference or historical proof.

## Route

- Prior public FFT: [visual FFT V2](../../tools/ci/rll_visual_fft_v2.py).
- Public stability contract: [RMRCTI ΔP](../canonicos/33_RMRCTI_OMEGA_DELTA_P_STABILITY.md).
- Prototype: [FFT V1](../../tools/research/rll_archaeophotonic_fft_v1.py).
- [Source registry](../../data/experiments/rll_archaeophotonic_fft_v1/sources.json), licenses apply per source, not the RLL-wide license. Preserve attribution; derivatives of CC BY-SA photographs must retain compatible terms.

## Run (Python + NumPy + Pillow; not freestanding)

From repository root, with NumPy and Pillow installed:

    python tools/research/rll_archaeophotonic_fft_v1.py --selftest

Download original images into a new local directory (no automatic commit):

    mkdir -p local-archaeology
    python - <<'PY'
    import hashlib, json, pathlib, urllib.request, io
    from PIL import Image
    p=pathlib.Path('data/experiments/rll_archaeophotonic_fft_v1/sources.json')
    records=[]
    for s in json.loads(p.read_text())['sources']:
        req=urllib.request.Request(s['download'],headers={'User-Agent':'RLL academic research (manual source acquisition)'})
        with urllib.request.urlopen(req,timeout=30) as r:
            b=r.read(32*1024*1024+1)
        if len(b)>32*1024*1024: raise ValueError('size limit')
        if s.get('provider_sha1') and hashlib.sha1(b).hexdigest()!=s['provider_sha1']: raise ValueError('source checksum mismatch')
        with Image.open(io.BytesIO(b)) as im:
            if list(im.size)!=s['expected_dimensions']: raise ValueError('dimensions mismatch')
            im.verify()
        out=pathlib.Path('local-archaeology')/(s['id']+'.jpg')
        with out.open('xb') as f: f.write(b)
        records.append(dict(s,sha256=hashlib.sha256(b).hexdigest(),bytes=len(b),local_file=str(out)))
    with pathlib.Path('local-archaeology/download_receipt.json').open('x') as f: json.dump(records,f,indent=2)
    PY

    python tools/research/rll_archaeophotonic_fft_v1.py local-archaeology/ulfberht_berlin.jpg --output local-archaeology/ulfberht-fft.json --orientations 8 --epsilon .1 --method bicubic --max-tiles 8

The downloader recipe has not been executed successfully in this session; network DNS was unavailable. Partial downloads must be reconciled before retries.

## Model boundary

Native full tiles, sampled uniformly by tile index; incomplete boundary tiles excluded. Common circular support; no calibrated physical polarimetry, ICC conversion, spectral sensor, surface normal recovery, or optical inverse problem. RGB, algebraic CMYK, BK=1-L and L are dependent representations; not nine independent measurements. Spatial FFT angular sectors represent frequency directions, not necessarily stroke directions. Four opposite pairs plus ambiguous form five exploratory categories, not an inferred universal taxonomy. Nearest, bilinear and bicubic interpolation are explicit; no definition of "bicentronics" is assumed. Rotational similarity is normalized complex inner product, not physical coherence. No pixel aggregation across scales yet. No toroidal fixed-point mapping from image pixels or FFT to RMRCTI has been approved. ΔP and K remain null in output; 0.18 is an existing declared test target, not a fitted value. Preserve nulls.

## Receipt

Code commit: a4f868f2852f62ed6451b28b1a263e3cbb0ce354.
Code Git blob: c44167d9450e53a632aeebcb3387ec84dfa490bf.
Local SHA-256: a70841115211cd67a38497ce58fe005bd28efb9f50b08b8eadc9fb4a68a1b1ef.
GitHub exact text readback and local Git blob match.
Local selftest: seven synthetic assertions passed. CLI smoke: synthetic 128×128 RGB stripes, 1 tile, 8 orientations with ±0.1 degrees = 24 observations, 9 derived channels per observation, claim_allowed=false.
No real archaeological analysis; CI not run; no merge, release or change to main.

## Falsifiers and next

1. Test repeated same-source captures, different artifacts, blank/corrosion-only controls, shuffled pixels, lighting changes, interpolation and resolution controls.
2. Reconcile image-to-torus feature mapping and K semantics before any ΔP calculation; pre-register groups and holdouts; avoid selecting the closest result to 0.18.
3. For historical thermal emission, require actual heated-material polarimetric measurements or separate historical evidence. Static photos alone cannot reconstruct ancient emission.

Rollback: leave isolated branch unmerged, or add a corrective successor. Preserve original files and source attribution.
