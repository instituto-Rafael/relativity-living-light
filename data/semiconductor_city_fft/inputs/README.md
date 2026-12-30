# Input directory for semiconductor city FFT

Place copies of the original, licensed micrographs here only when their
provenance permits repository storage. The producer does not need the image to
be committed: a private path can be passed with `--input-dir`.

For every image, keep a sidecar record or external manifest containing:

- source URL or acquisition identifier;
- acquisition date and modality (SEM, TEM, AFM, optical, EBIC, etc.);
- original byte hash;
- pixel pitch and calibration method;
- ROI policy and any preprocessing;
- license/privacy status.

Do not put credentials, private customer imagery, or unlicensed third-party
images in this directory. An unsupported or unreadable file is recorded as
`BLOCKED` by the batch manifest when the command is run.
