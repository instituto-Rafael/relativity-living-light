from __future__ import annotations

import json
import unittest
from pathlib import Path

from scripts.validate_rll_multimessenger_observation import ManifestError, validate_manifest

ROOT = Path(__file__).resolve().parents[1]


def base(route: str, messenger: str, role: str) -> dict:
    return {
        "schema": "rll.multimessenger_observation.v1",
        "manifest_id": "synthetic-" + route.lower(),
        "route_id": route,
        "evidence_state": "SYNTHETIC",
        "source": {
            "authority": "SYNTHETIC_FIXTURE",
            "release": "not_a_real_release",
            "uri": "https://example.invalid/synthetic-only",
            "license": "synthetic_fixture",
            "sha256": None,
        },
        "time_window": {
            "start_utc": "2026-01-01T00:00:00Z",
            "end_utc": "2026-01-01T00:01:00Z",
        },
        "instrument": {"name": "synthetic-instrument", "messenger": messenger},
        "measurement": {},
        "calibration": {"version": "synthetic-v1"},
        "uncertainty": {
            "statistical_declared": True,
            "systematics_declared": True,
            "covariance_state": "TOKEN_VAZIO",
        },
        "use_policy": {
            "role": role,
            "direct_cosmological_likelihood": False,
            "mutates_raw_data": False,
            "updates_priors": False,
            "updates_parameters": False,
            "promotes_claim": False,
        },
        "epistemic_boundary": {
            "claim_allowed": False,
            "unresolved": "synthetic fixture only; no real source ingested",
        },
    }


class MultimessengerObservationTests(unittest.TestCase):
    def test_desi_spectrum_requires_wavelength_flux_mask_and_resolution(self):
        data = base("DESI_DR1_PHOTON_SPECTRUM", "PHOTON", "spectral_observation_input")
        data["measurement"] = {
            "spectral_axis": {"kind": "wavelength", "unit": "Angstrom", "sample_count": 2},
            "flux": {"unit": "flux_unit", "sample_count": 2},
            "inverse_variance": {"unit": "inverse_flux_variance", "sample_count": 2},
            "mask": {"unit": "bitmask", "sample_count": 2},
            "resolution_matrix": {"uri": "https://example.invalid/lsf", "sha256": None},
        }
        data["calibration"].update({
            "wavelength_solution": "synthetic",
            "flux_calibration": "synthetic",
            "sky_subtraction": "synthetic",
            "instrument_response": "synthetic_lsf_psf",
        })
        self.assertEqual(validate_manifest(data)["status"], "PASS_STRUCTURAL_ONLY")
        del data["measurement"]["mask"]
        with self.assertRaises(ManifestError):
            validate_manifest(data)

    def test_desi_dr2_derived_requires_full_covariance_and_no_spectral_axis(self):
        data = base("DESI_DR2_DERIVED_COSMOLOGY", "PHOTON_DERIVED_STATISTIC", "derived_likelihood_input")
        for key in ("observable_vector", "data_vector", "full_covariance"):
            data["measurement"][key] = {"uri": "https://example.invalid/" + key, "sha256": None}
        data["calibration"].update({
            "likelihood_definition": "synthetic",
            "redshift_bin_definition": "synthetic",
            "fiducial_cosmology_definition": "synthetic",
        })
        data["uncertainty"]["covariance_state"] = "DECLARED"
        self.assertEqual(validate_manifest(data)["route_id"], "DESI_DR2_DERIVED_COSMOLOGY")
        data["measurement"]["spectral_axis"] = {"kind": "wavelength", "unit": "Angstrom"}
        with self.assertRaises(ManifestError):
            validate_manifest(data)

    def test_icecube_track_requires_neutrino_response_and_rejects_wavelength(self):
        data = base("ICECUBE_TRACK_NEUTRINO", "NEUTRINO", "neutrino_observation_input")
        data["measurement"] = {
            "event_time_utc": "2026-01-01T00:00:30Z",
            "right_ascension_deg": 12.0,
            "declination_deg": -5.0,
            "energy_estimator_GeV": 1000.0,
            "event_selection": "synthetic_track_selection",
        }
        for key in ("effective_area", "energy_response", "angular_response", "atmospheric_muon_background", "atmospheric_neutrino_background", "ice_optical_model", "dom_response"):
            data["instrument"][key] = {"uri": "https://example.invalid/" + key, "sha256": None}
        self.assertEqual(validate_manifest(data)["route_id"], "ICECUBE_TRACK_NEUTRINO")
        data["measurement"]["spectral_axis"] = {"kind": "wavelength", "unit": "nm"}
        with self.assertRaises(ManifestError):
            validate_manifest(data)

    def test_icecube_ice_calibration_is_not_a_neutrino_event(self):
        data = base("ICECUBE_IN_ICE_OPTICAL_CALIBRATION", "CALIBRATION_PHOTON", "detector_calibration_only")
        data["measurement"] = {
            "calibration_source_id": "synthetic-flasher",
            "dom_charge_or_time": "synthetic-reference",
            "ice_absorption_model": "synthetic-absorption",
            "ice_scattering_model": "synthetic-scattering",
        }
        data["calibration"].update({"dom_response": "synthetic", "geometry_version": "synthetic"})
        self.assertEqual(validate_manifest(data)["route_id"], "ICECUBE_IN_ICE_OPTICAL_CALIBRATION")
        data["use_policy"]["role"] = "neutrino_observation_input"
        with self.assertRaises(ManifestError):
            validate_manifest(data)

    def test_weather_context_is_covariate_only(self):
        data = base("ENVIRONMENTAL_EXPOSURE_CONTEXT", "ENVIRONMENTAL_STATE", "instrument_calibration_covariate_only")
        data["instrument"]["site_id"] = "synthetic-site"
        data["context_domain"] = "OPTICAL_SITE_ATMOSPHERE"
        data["measurement"]["variables"] = [
            {"name": "air_temperature", "value": 10.0, "unit": "degC", "uncertainty": 0.2, "valid": True},
            {"name": "pressure", "value": 900.0, "unit": "hPa", "uncertainty": 1.0, "valid": True},
        ]
        data["linked_observations"] = [{
            "id": "synthetic-desi-exposure-1",
            "route_id": "DESI_DR1_PHOTON_SPECTRUM",
            "site_id": "synthetic-site",
            "time_window": data["time_window"],
        }]
        self.assertEqual(validate_manifest(data)["route_id"], "ENVIRONMENTAL_EXPOSURE_CONTEXT")
        data["use_policy"]["role"] = "derived_likelihood_input"
        with self.assertRaises(ManifestError):
            validate_manifest(data)

    def test_missing_is_not_zero_and_claim_gate_is_fail_closed(self):
        data = base("ENVIRONMENTAL_EXPOSURE_CONTEXT", "ENVIRONMENTAL_STATE", "instrument_calibration_covariate_only")
        data["instrument"]["site_id"] = "synthetic-site"
        data["context_domain"] = "OPTICAL_SITE_ATMOSPHERE"
        data["measurement"]["variables"] = [
            {"name": "wind", "value": 0.0, "unit": "m_s-1", "uncertainty": 0.1, "valid": True}
        ]
        data["linked_observations"] = [{
            "id": "synthetic-exposure",
            "route_id": "DESI_DR1_PHOTON_SPECTRUM",
            "site_id": "synthetic-site",
            "time_window": data["time_window"],
        }]
        data["epistemic_boundary"]["claim_allowed"] = True
        with self.assertRaises(ManifestError):
            validate_manifest(data)

    def test_real_observation_requires_source_hash(self):
        data = base("ENVIRONMENTAL_EXPOSURE_CONTEXT", "ENVIRONMENTAL_STATE", "instrument_calibration_covariate_only")
        data["instrument"]["site_id"] = "synthetic-site"
        data["context_domain"] = "OPTICAL_SITE_ATMOSPHERE"
        data["measurement"]["variables"] = [
            {"name": "wind", "value": 0.0, "unit": "m_s-1", "uncertainty": 0.1, "valid": True}
        ]
        data["linked_observations"] = [{
            "id": "synthetic-exposure",
            "route_id": "DESI_DR1_PHOTON_SPECTRUM",
            "site_id": "synthetic-site",
            "time_window": data["time_window"],
        }]
        data["evidence_state"] = "OBSERVATIONAL"
        with self.assertRaises(ManifestError):
            validate_manifest(data)

    def test_registry_is_additive_and_neuromorphic_adapter_stays_disabled(self):
        contract = json.loads(
            (ROOT / "data" / "contracts" / "rll_multimessenger_calibration_routes.v1.json").read_text(encoding="utf-8")
        )
        self.assertIs(contract["claim_allowed"], False)
        route_ids = [item["id"] for item in contract["routes"]]
        self.assertEqual(len(route_ids), len(set(route_ids)))
        self.assertIn("DESI_DR1_PHOTON_SPECTRUM", route_ids)
        self.assertIn("ICECUBE_TRACK_NEUTRINO", route_ids)
        neuro = contract["neuro_adaptation"]
        self.assertEqual(neuro["status"], "DISABLED_PENDING_PURE_READ_PATH_AND_PARITY_TESTS")
        self.assertIs(neuro["writeback_enabled"], False)
        self.assertIs(neuro["parameter_adaptation_enabled"], False)

    def test_environment_join_requires_same_site_and_overlapping_utc_window(self):
        data = base("ENVIRONMENTAL_EXPOSURE_CONTEXT", "ENVIRONMENTAL_STATE", "instrument_calibration_covariate_only")
        data["context_domain"] = "OPTICAL_SITE_ATMOSPHERE"
        data["instrument"]["site_id"] = "site-A"
        data["measurement"]["variables"] = [
            {"name": "wind", "value": 0.0, "unit": "m_s-1", "uncertainty": 0.1, "valid": True}
        ]
        data["linked_observations"] = [{
            "id": "desi-exp",
            "route_id": "DESI_DR1_PHOTON_SPECTRUM",
            "site_id": "site-B",
            "time_window": {"start_utc": "2026-01-01T00:00:30Z", "end_utc": "2026-01-01T00:01:30Z"},
        }]
        with self.assertRaises(ManifestError):
            validate_manifest(data)
        data["linked_observations"][0]["site_id"] = "site-A"
        data["linked_observations"][0]["time_window"] = {
            "start_utc": "2026-01-01T00:02:00Z",
            "end_utc": "2026-01-01T00:03:00Z",
        }
        with self.assertRaises(ManifestError):
            validate_manifest(data)

    def test_icecube_atmospheric_background_is_separate_from_in_ice_optics(self):
        data = base("ENVIRONMENTAL_EXPOSURE_CONTEXT", "ENVIRONMENTAL_STATE", "detector_background_covariate_only")
        data["context_domain"] = "ICECUBE_ATMOSPHERIC_SHOWER_BACKGROUND"
        data["instrument"]["site_id"] = "south-pole-atmosphere"
        data["measurement"]["variables"] = [{
            "name": "effective_atmospheric_temperature",
            "value": -40.0,
            "unit": "degC",
            "uncertainty": 1.0,
            "valid": True,
        }]
        data["linked_observations"] = [{
            "id": "icecube-track-window",
            "route_id": "ICECUBE_TRACK_NEUTRINO",
            "site_id": "south-pole-atmosphere",
            "time_window": data["time_window"],
        }]
        self.assertEqual(validate_manifest(data)["route_id"], "ENVIRONMENTAL_EXPOSURE_CONTEXT")
        data["context_domain"] = "LOCAL_DETECTOR_MEDIUM"
        with self.assertRaises(ManifestError):
            validate_manifest(data)

    def test_missing_environment_value_requires_typed_token_not_zero(self):
        data = base("ENVIRONMENTAL_EXPOSURE_CONTEXT", "ENVIRONMENTAL_STATE", "instrument_calibration_covariate_only")
        data["context_domain"] = "OPTICAL_SITE_ATMOSPHERE"
        data["instrument"]["site_id"] = "site-A"
        data["measurement"]["variables"] = [{
            "name": "wind", "value": None, "unit": "m_s-1", "uncertainty": None, "valid": False
        }]
        data["linked_observations"] = [{
            "id": "desi-exp",
            "route_id": "DESI_DR1_PHOTON_SPECTRUM",
            "site_id": "site-A",
            "time_window": data["time_window"],
        }]
        with self.assertRaises(ManifestError):
            validate_manifest(data)
        data["measurement"]["variables"][0]["missing_token"] = "TOKEN_VAZIO_SENSOR_MISSING"
        self.assertEqual(validate_manifest(data)["route_id"], "ENVIRONMENTAL_EXPOSURE_CONTEXT")

    def test_non_object_use_policy_fails_closed(self):
        data = base("ENVIRONMENTAL_EXPOSURE_CONTEXT", "ENVIRONMENTAL_STATE", "instrument_calibration_covariate_only")
        data["instrument"]["site_id"] = "synthetic-site"
        data["context_domain"] = "OPTICAL_SITE_ATMOSPHERE"
        data["measurement"]["variables"] = [
            {"name": "wind", "value": 0.0, "unit": "m_s-1", "uncertainty": 0.1, "valid": True}
        ]
        data["linked_observations"] = [{
            "id": "synthetic-exposure",
            "route_id": "DESI_DR1_PHOTON_SPECTRUM",
            "site_id": "synthetic-site",
            "time_window": data["time_window"],
        }]
        data["use_policy"] = []
        with self.assertRaises(ManifestError):
            validate_manifest(data)

    def test_bad_time_window_is_rejected(self):
        data = base("ENVIRONMENTAL_EXPOSURE_CONTEXT", "ENVIRONMENTAL_STATE", "instrument_calibration_covariate_only")
        data["instrument"]["site_id"] = "synthetic-site"
        data["context_domain"] = "OPTICAL_SITE_ATMOSPHERE"
        data["measurement"]["variables"] = [
            {"name": "wind", "value": 0.0, "unit": "m_s-1", "uncertainty": 0.1, "valid": True}
        ]
        data["linked_observations"] = [{
            "id": "synthetic-exposure",
            "route_id": "DESI_DR1_PHOTON_SPECTRUM",
            "site_id": "synthetic-site",
            "time_window": data["time_window"],
        }]
        data["time_window"]["start_utc"] = "2026-01-01T00:01:00Z"
        data["time_window"]["end_utc"] = "2026-01-01T00:00:00Z"
        with self.assertRaises(ManifestError):
            validate_manifest(data)

    def test_schema_accepts_synthetic_fixture_and_rejects_schema_invalidity(self):
        from jsonschema import Draft202012Validator
        schema = json.loads(
            (ROOT / "schemas" / "rll_multimessenger_observation.v1.schema.json").read_text(encoding="utf-8")
        )
        fixture = json.loads(
            (ROOT / "data" / "synthetic" / "rll_multimessenger_observation.example.json").read_text(encoding="utf-8")
        )
        Draft202012Validator.check_schema(schema)
        Draft202012Validator(schema).validate(fixture)
        fixture["epistemic_boundary"]["claim_allowed"] = True
        with self.assertRaises(Exception):
            Draft202012Validator(schema).validate(fixture)

    def test_desi_sample_count_rejects_boolean(self):
        data = base("DESI_DR1_PHOTON_SPECTRUM", "PHOTON", "spectral_observation_input")
        data["measurement"] = {
            "spectral_axis": {"kind": "wavelength", "unit": "Angstrom", "sample_count": True},
            "flux": {"unit": "flux_unit", "sample_count": True},
            "inverse_variance": {"unit": "inverse_flux_variance", "sample_count": True},
            "mask": {"unit": "bitmask", "sample_count": True},
            "resolution_matrix": {"uri": "https://example.invalid/lsf", "sha256": None},
        }
        data["calibration"].update({
            "wavelength_solution": "synthetic",
            "flux_calibration": "synthetic",
            "sky_subtraction": "synthetic",
            "instrument_response": "synthetic_lsf_psf",
        })
        with self.assertRaises(ManifestError):
            validate_manifest(data)

    def test_icecube_rejects_out_of_range_coordinates_and_event_time(self):
        data = base("ICECUBE_TRACK_NEUTRINO", "NEUTRINO", "neutrino_observation_input")
        data["measurement"] = {
            "event_time_utc": "2026-01-01T00:00:30Z",
            "right_ascension_deg": -1.0,
            "declination_deg": -5.0,
            "energy_estimator_GeV": 1000.0,
            "event_selection": "synthetic_track_selection",
        }
        for key in ("effective_area", "energy_response", "angular_response", "atmospheric_muon_background", "atmospheric_neutrino_background", "ice_optical_model", "dom_response"):
            data["instrument"][key] = {"uri": "https://example.invalid/" + key, "sha256": None}
        with self.assertRaises(ManifestError):
            validate_manifest(data)
        data["measurement"]["right_ascension_deg"] = 12.0
        data["measurement"]["event_time_utc"] = "2026-01-01T00:02:00Z"
        with self.assertRaises(ManifestError):
            validate_manifest(data)

    def test_environment_measurements_reject_boolean_values_and_negative_uncertainty(self):
        data = base("ENVIRONMENTAL_EXPOSURE_CONTEXT", "ENVIRONMENTAL_STATE", "instrument_calibration_covariate_only")
        data["instrument"]["site_id"] = "synthetic-site"
        data["context_domain"] = "OPTICAL_SITE_ATMOSPHERE"
        data["measurement"]["variables"] = [
            {"name": "air_temperature", "value": True, "unit": "degC", "uncertainty": 0.2, "valid": True}
        ]
        data["linked_observations"] = [{
            "id": "synthetic-desi-exposure",
            "route_id": "DESI_DR1_PHOTON_SPECTRUM",
            "site_id": "synthetic-site",
            "time_window": data["time_window"],
        }]
        with self.assertRaises(ManifestError):
            validate_manifest(data)
        data["measurement"]["variables"][0]["value"] = 10.0
        data["measurement"]["variables"][0]["uncertainty"] = -0.2
        with self.assertRaises(ManifestError):
            validate_manifest(data)


if __name__ == "__main__":
    unittest.main()
