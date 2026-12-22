# Orbital perturbations V1 — opt-in reference
Sources: Notion mathematical inventory 43def414052281929626dacaf7c0e01b; Supabase rafaelia_formulas sections 3,6,8,9,10,12; existing scripts/validation/rll_geometry_orbit_fields_v1.py.
SI units. Central relative coordinates, prescribed third-body positions, test-particle 1PN, J2 aligned with z. Spectroscopy uses first-order Doppler and weak-field gravitational shift. Mass inversion conditional on known inclination and stellar mass. Lensing is point-mass weak deflection only.
Routes: ORB geometry/Newton/third-body/tidal/J2/1PN; SPEC Doppler/gravitational shift; INV conditional RV mass. Existing oracle remains unchanged. No cosmological likelihood binding.
Pending: trajectory integrator, full N-body backreaction, spin, radiation reaction, resonance, instrument likelihood, astrometry, covariance, real data and independent validation. No claim of numerical advantage or new physics.
Run: python -m unittest discover -s tests -p test_orbital_perturbations_v1.py
Rollback: do not merge draft; if later integrated use reviewed successor/revert. claim_allowed=false.
