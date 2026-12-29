# RLL Multimessenger Calibration Bridge V1

**Status:** additive, fail-closed structural bridge  
**Canonical base:** rll/lab  
**Claim state:** claim_allowed=false  
**Workflow policy:** reuse existing test/validation routes; no new workflow

## 1. Purpose

This bridge makes the intended separation operational: meteorology and microphysical measurements can calibrate or explain an instrument/exposure, while DESI and IceCube observations retain different messenger models, response functions, uncertainties and likelihoods. It composes the existing CLOSURE_L13 observer router, instrument operator routes, environmental signal manifest and Cânone 29 V2 rather than replacing them.

The governing chain is:

physical source -> emitted messenger -> propagation medium -> detector and response -> calibrated measurement -> reconstructed observable -> likelihood (only when its own gates pass) -> bounded claim.

No arrow is inferred from a nearby data source or from a good fit.

## 2. DESI routes

### DESI DR1 spectra

The photon-spectrum adapter requires a wavelength axis in Angstrom, flux, inverse variance, mask, resolution matrix, calibration versions and spectral response metadata. Weather/site context may be joined to the same exposure by site and UTC interval. Such context is a nuisance/calibration covariate for transparency, seeing, extinction, instrument state or quality control; it is not a free cosmological predictor.

### DESI DR2 derived cosmology

BAO vectors, chains and posterior products are a different data level from raw spectra. A DR2 derived product must carry its official release definition, redshift bins, observable vector, full covariance and nuisance accounting. It must not be described as a DR2 spectrum. The current public data state is PUBLIC_DERIVED_RESULTS_AVAILABLE_SPECTRA_NOT_RELEASED; DR1 is the current public spectral-data route used by this contract.

## 3. IceCube routes

### Neutrino track events

IceCube track-like events use neutrino energy estimators, celestial direction, time, event selection, effective area, angular and energy response, atmospheric muon/neutrino backgrounds, detector geometry, DOM response and the optical model of Antarctic ice. The astrophysical messenger is the neutrino. Cherenkov photons are the detector's internal signal path.

A neutrino event is therefore not encoded as an optical wavelength spectrum. Atmospheric refraction for an optical telescope is not interchangeable with absorption/scattering in Antarctic ice.

### In-ice optical calibration

Flasher/DOM or equivalent in-ice calibration is a separate record family. It constrains the optical response of the medium and detector; it is not itself an astrophysical neutrino event.

## 4. Meteorology and microphysics

An environmental record must name the station/site, sensor, calibration version, UTC interval, variables, physical units, uncertainty and validity mask. It can attach to a detector exposure only with an explicit time/site join. Missing or stale fields remain TOKEN_VAZIO plus a validity mask; they are never replaced with zero.

Allowed roles are domain-specific:
- instrument_calibration_covariate_only for DESI site atmosphere;
- detector_background_covariate_only for an IceCube atmospheric-shower background model;
- detector_calibration_only for local medium/detector calibration.

The validator requires the linked route, same site and overlapping UTC interval. Prohibited default: direct entry into a cosmological likelihood or selection of dark-sector parameters. A physical cross-domain effect would need its own mechanism, preregistered observable, baseline, cross-covariance and falsifier.

## 5. Neuromorphic / RAFAELIA_Private boundary

The private NeuromorphicCore was inspected at source level. Its processing path changes memory strengths/access metadata and context state; learn=false does not establish a pure read-only operation. Consequently the adapter is disabled until a side-effect-free inference/query mode and parity tests are available.

Future admissible use is limited to suggesting a route, missing-data priority or diagnostic numerical resolution. It may not modify raw data, covariance, likelihood, priors, cosmological parameters or claims. Human review is mandatory.

The geometric adaptive feature router already permits numerical resolution, synthetic-fixture density and routing priority while blocking physical parameter adaptation. This bridge preserves that boundary.

## 6. Reproducibility gates

A real observation requires immutable source identity, pinned release, license, URI, SHA-256, UTC interval, calibration/response references, units, statistical and systematic uncertainty, covariance state, event/exposure selection and an explicit falsifier.

Joint use across DESI, IceCube and environmental context requires an explicit shared parameter plus cross-covariance, or a justified independence argument. It is not enough that records have similar timestamps.

Structural validation is not a scientific result. All records in this bridge retain claim_allowed=false.

## 7. Source anchors

- DESI public DR1 spectra/data: https://data.desi.lbl.gov/public/dr1/
- DESI papers and DR2 product status: https://data.desi.lbl.gov/doc/papers/. The DESI papers page states that DR2 spectra/redshifts are not yet released, while DR2 BAO chains and posterior-maximization products are available.
- IceCube IceTracks-DR2 public release: https://icecube.wisc.edu/science/data-releases/. It covers 14 years of track-like observations and documents improvements in detector calibration and event processing.
- IceCube open-data format: https://icecube.umd.edu/PublicData/, which describes trigger/time and DOM photo-electron records (charge, DOM position and photon arrival time); that is a detector data path, not a neutrino wavelength spectrum.

## 8. Current execution state

DESI DR1 raw-spectrum ingestion: NOT_EXECUTED  
DESI DR2 official derived-vector materialize: NOT_EXECUTED  
IceTracks-DR2 event ingestion: NOT_EXECUTED  
IceCube in-ice calibration ingestion: NOT_EXECUTED  
site/time weather-to-exposure join: NOT_EXECUTED  
cross-messenger joint likelihood: NOT_EXECUTED  
RAFAELIA_Private pure read-only adapter: BLOCKED

## Ω — Close

F_ok: existing observer, instrument, weather and spectral registries are composed with explicit DESI/IceCube lanes and no cross-messenger conflation.

F_gap: no real data were ingested in this change; response functions, complete covariances and exposure-time joins remain data-specific.

F_next: select one licensed DESI DR1 exposure and one IceTracks-DR2 sample; materialize checksummed manifests independently before any joint inference.
