# RLL Archaeophotonic FFT V2 — scoped receipt

Parent: RLL_ARCHAEOPHOTONIC_MULTICHANNEL_FFT_V1.md. Additive, no main change.
Code commit 05ce1ab70fa800c896ea9d890440e9ee1f705d76.
Code blob 5e71d7f11a0f8e1e187154ec9eef60ef89883fa9.
Local SHA-256 6e8b2bc2a09588cd6549bf0d9819dc85234417d9e4cf55087dcd9bd5e6ac2d47.
GitHub exact text readback and local blob equality confirmed.
V1 regression 7 assertions; V2 9 assertions; synthetic CLI 27 observations (9 channels x 3 scales).
Repeated synthetic JSON byte-identical: SHA-256 4e1c7b790f0b75b2abbc09a73414f91ed92365daaa7901e2986009e5480ae5fe.
Max inverse residual 2.220446049250313e-16; max absolute Parseval residual 1.8189894035458565e-12.
Peak/nonpeak counts 3/0 per scale among RGB on the synthetic control; delta_p=null, not zero.
K_parameter=null. claim_allowed=false. Real image acquisition, real holdouts, CI, merge and freestanding port NOT_RUN.

## Route and limitations

V2 imports V1 layer/sector functions. V1 rotation and interpolation remain available separately; V2 uses central native tile only and scales 1,2,4 with block averaging. Inverse reconstruction is numerically checked, not exported as images. Parseval checked before DC removal. Candidate torus mapping is new and noncanonical: u=2π entropy, v=2π max axis energy fraction; c=.25(1+.35 cos(v)) exp(iu). Peak >=.6 is an exploratory chosen threshold, not the canonical gate 3/4/8. The candidate mapping and peak label share features; association can be induced by construction. No parameter tuning toward .18. RGB channels, derived channels and scales are dependent, not independent runs. K=30/70 remains undefined. Test independent photographs and regions, permutation and illumination controls, preregister parameters and report all negative outcomes.

## Public scientific references (metadata/abstract scope)

- Dai et al. (2020), RTI for metal surface traces, https://doi.org/10.1117/12.2574408
- Giachetti et al. (2017), multispectral RTI, https://doi.org/10.2312/gch.20171288
- V1 public RMRCTI contract: docs/canonicos/33_RMRCTI_OMEGA_DELTA_P_STABILITY.md

Single RGB-derived CMYK is not measured multispectral imaging or RTI; no physical inference.

## Additional public source candidate (not downloaded)

Sæbø blade photograph, 484x184, 2004; Arild Nybø, derivative crop/rotation by Dbachmann; CC BY-SA 2.0.
https://commons.wikimedia.org/wiki/File:Saebo_sword_blade_inscription.jpg
https://upload.wikimedia.org/wikipedia/commons/8/83/Saebo_sword_blade_inscription.jpg
https://creativecommons.org/licenses/by-sa/2.0/
Web image preview retrieved, local original download failed. SHA256=null. Separate source type from historical drawing.

Run: python tools/research/rll_archaeophotonic_fft_v2.py --selftest
Rollback: leave branch unmerged or append corrective successor.
