#!/usr/bin/env python3
"""Fail-closed validator for typed DESI, IceCube and environmental manifests.

No network access. No raw-data mutation. Structural validation is not
scientific validation and never promotes a cosmological claim.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
from datetime import datetime
from pathlib import Path
from typing import Any

SCHEMA = "rll.multimessenger_observation.v1"
ROUTES = {
    "DESI_DR1_PHOTON_SPECTRUM",
    "DESI_DR2_DERIVED_COSMOLOGY",
    "ICECUBE_TRACK_NEUTRINO",
    "ICECUBE_IN_ICE_OPTICAL_CALIBRATION",
    "ENVIRONMENTAL_EXPOSURE_CONTEXT",
}
HEX64 = re.compile(r"^[0-9a-f]{64}$")


class ManifestError(ValueError):
    """A manifest violates a declared structural invariant."""


def require(condition: bool, message: str) -> None:
    if condition:
        raise ManifestError(message)


def nonempty(value: Any) -> bool:
    return isinstance(value, str) and bool(value.strip())


def finite_number(value: Any) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(float(value))


def valid_sha(value: Any, required: bool) -> bool:
    if value is None and not required:
        return True
    return isinstance(value, str) and bool(HEX64.fullmatch(value))


def valid_utc(value: Any) -> bool:
    if not nonempty(value) or not value.endswith("Z"):
        return False
    try:
        datetime.fromisoformat(value[:-1] + "+00:00")
        return True
    except ValueError:
        return False


def valid_ref(value: Any, real: bool) -> bool:
    return (
        isinstance(value, dict)
        and isinstance(value.get("uri"), str)
        and value["uri"].startswith("https://")
        and valid_sha(value.get("sha256"), required=real)
    )


def validate_manifest(data: dict[str, Any]) -> dict[str, Any]:
    require(not isinstance(data, dict), "manifest root must be an object")
    required = {
        "schema", "manifest_id", "route_id", "evidence_state", "source",
        "time_window", "instrument", "measurement", "calibration",
        "uncertainty", "use_policy", "epistemic_boundary",
    }
    require(not required.issubset(data), f"missing top-level fields: {sorted(required - data.keys())}")
    require(data.get("schema") != SCHEMA, "unexpected schema")
    require(not nonempty(data.get("manifest_id")), "manifest_id must be non-empty")

    route = data["route_id"]
    require(route not in ROUTES, "unknown route_id")
    state = data["evidence_state"]
    require(state not in {"SYNTHETIC", "PUBLIC_NOT_INGESTED", "OBSERVATIONAL", "IN_SITU", "TOKEN_VAZIO"}, "invalid evidence_state")
    real = state in {"OBSERVATIONAL", "IN_SITU"}

    source = data["source"]
    require(not isinstance(source, dict), "source must be an object")
    for key in ("authority", "release", "uri", "license"):
        require(not nonempty(source.get(key)), f"source.{key} must be non-empty")
    require(not source["uri"].startswith("https://"), "source.uri must use HTTPS")
    require(not valid_sha(source.get("sha256"), required=real), "real observations require a pinned source SHA-256")

    window = data["time_window"]
    require(not isinstance(window, dict), "time_window must be an object")
    require(not valid_utc(window.get("start_utc")) or not valid_utc(window.get("end_utc")), "time window must be ISO-8601 UTC ending in Z")
    require(window["end_utc"] < window["start_utc"], "time_window end precedes start")

    instrument = data["instrument"]
    measurement = data["measurement"]
    calibration = data["calibration"]
    uncertainty = data["uncertainty"]
    use = data["use_policy"]
    for name, value in (
        ("instrument", instrument), ("measurement", measurement),
        ("calibration", calibration), ("uncertainty", uncertainty),
        ("use_policy", use),
    ):
        require(not isinstance(value, dict), f"{name} must be an object")
    require(not nonempty(instrument.get("name")), "instrument.name is required")
    require(not nonempty(calibration.get("version")), "calibration.version is required")
    require(uncertainty.get("statistical_declared") is not True, "statistical uncertainty must be declared")
    require(uncertainty.get("systematics_declared") is not True, "systematic uncertainty must be declared")
    require(uncertainty.get("covariance_state") not in {"DECLARED", "DIAGONAL_ONLY", "TOKEN_VAZIO", "NOT_APPLICABLE"}, "invalid covariance_state")

    if route == "DESI_DR1_PHOTON_SPECTRUM":
        require(instrument.get("messenger") != "PHOTON", "DESI spectra require messenger=PHOTON")
        axis = measurement.get("spectral_axis")
        require(not isinstance(axis, dict) or axis.get("kind") != "wavelength" or axis.get("unit") not in {"Angstrom", "angstrom"}, "DESI spectra require wavelength in Angstrom")
        count = axis.get("sample_count")
        require(not isinstance(count, int) or isinstance(count, bool) or count <= 0, "spectral_axis.sample_count must be a positive integer")
        for key in ("flux", "inverse_variance", "mask"):
            value = measurement.get(key)
            require(not isinstance(value, dict), f"measurement.{key} is required")
            require(value.get("sample_count") != count or not nonempty(value.get("unit")), f"{key} sample_count/unit mismatch")
        require(not isinstance(measurement.get("resolution_matrix"), dict), "resolution_matrix is required")
        require(not valid_ref(measurement["resolution_matrix"], real), "resolution_matrix needs HTTPS URI and source SHA when real")
        for key in ("wavelength_solution", "flux_calibration", "sky_subtraction", "instrument_response"):
            require(not nonempty(calibration.get(key)), f"calibration.{key} is required")
        require(use.get("role") not in {"instrument_calibration_input", "spectral_observation_input"}, "invalid DESI spectrum use role")

    elif route == "DESI_DR2_DERIVED_COSMOLOGY":
        require(instrument.get("messenger") != "PHOTON_DERIVED_STATISTIC", "DESI DR2 derived product requires PHOTON_DERIVED_STATISTIC")
        require("spectral_axis" in measurement, "DESI derived products cannot be labeled raw spectra")
        for key in ("observable_vector", "data_vector", "full_covariance"):
            require(not valid_ref(measurement.get(key), real), f"measurement.{key} needs pinned HTTPS URI and SHA when real")
        for key in ("likelihood_definition", "redshift_bin_definition", "fiducial_cosmology_definition"):
            require(not nonempty(calibration.get(key)), f"calibration.{key} is required")
        require(uncertainty.get("covariance_state") != "DECLARED", "DESI derived likelihood input requires full covariance")
        require(use.get("role") != "derived_likelihood_input", "DESI derived role must be derived_likelihood_input")

    elif route == "ICECUBE_TRACK_NEUTRINO":
        require(instrument.get("messenger") != "NEUTRINO", "IceCube track route requires messenger=NEUTRINO")
        require("spectral_axis" in measurement or "wavelength" in measurement, "neutrino events cannot be encoded as optical wavelength spectra")
        for key in ("event_time_utc", "right_ascension_deg", "declination_deg", "energy_estimator_GeV", "event_selection"):
            require(key not in measurement, f"measurement.{key} is required")
        require(not valid_utc(measurement.get("event_time_utc")), "event_time_utc must be ISO-8601 UTC")
        event_time = measurement["event_time_utc"]
        require(event_time < window["start_utc"] or event_time > window["end_utc"], "IceCube event_time_utc is outside the manifest time window")
        ra = measurement["right_ascension_deg"]
        dec = measurement["declination_deg"]
        energy = measurement["energy_estimator_GeV"]
        require(not finite_number(ra) or ra < 0.0 or ra >= 360.0, "right_ascension_deg must be finite and in [0, 360)")
        require(not finite_number(dec) or dec < -90.0 or dec > 90.0, "declination_deg must be finite and in [-90, 90]")
        require(not finite_number(energy) or energy <= 0.0, "energy_estimator_GeV must be finite and positive")
        for key in ("effective_area", "energy_response", "angular_response", "atmospheric_muon_background", "atmospheric_neutrino_background", "ice_optical_model", "dom_response"):
            require(not valid_ref(instrument.get(key), real), f"instrument.{key} reference is required")
        require(use.get("role") != "neutrino_observation_input", "IceCube track role must be neutrino_observation_input")

    elif route == "ICECUBE_IN_ICE_OPTICAL_CALIBRATION":
        require(instrument.get("messenger") != "CALIBRATION_PHOTON", "in-ice calibration requires messenger=CALIBRATION_PHOTON")
        for key in ("calibration_source_id", "dom_charge_or_time", "ice_absorption_model", "ice_scattering_model"):
            require(key not in measurement, f"measurement.{key} is required")
        for key in ("dom_response", "geometry_version"):
            require(not nonempty(calibration.get(key)), f"calibration.{key} is required")
        require(use.get("role") != "detector_calibration_only", "in-ice calibration role must be detector_calibration_only")

    elif route == "ENVIRONMENTAL_EXPOSURE_CONTEXT":
        require(instrument.get("messenger") != "ENVIRONMENTAL_STATE", "environment route requires messenger=ENVIRONMENTAL_STATE")
        require(not nonempty(instrument.get("site_id")), "environment instrument.site_id is required")
        variables = measurement.get("variables")
        require(not isinstance(variables, list) or not variables, "environment variables must be a non-empty list")
        for index, item in enumerate(variables):
            require(not isinstance(item, dict), f"variables[{index}] must be an object")
            for key in ("name", "value", "unit", "uncertainty", "valid"):
                require(key not in item, f"variables[{index}].{key} is required")
            require(not nonempty(item.get("name")), f"variables[{index}].name is required")
            require(not nonempty(item.get("unit")), f"variables[{index}].unit is required")
            measured_value = item.get("value")
            measured_uncertainty = item.get("uncertainty")
            if measured_value is not None:
                require(not finite_number(measured_value), f"variables[{index}].value must be a finite number or null")
                require(not finite_number(measured_uncertainty) or measured_uncertainty < 0.0, f"variables[{index}].uncertainty must be finite and non-negative for a valid measurement")
            elif measured_uncertainty is not None:
                require(not finite_number(measured_uncertainty) or measured_uncertainty < 0.0, f"variables[{index}].uncertainty must be finite and non-negative when present")
            if item.get("value") is None:
                require(item.get("valid") is not False or not nonempty(item.get("missing_token")), f"variables[{index}] missing value requires valid=false and typed missing_token")
            else:
                require(item.get("valid") is not True, f"variables[{index}] with value must have valid=true")

        context_domains = {
            "OPTICAL_SITE_ATMOSPHERE": ("instrument_calibration_covariate_only", "DESI_DR1_PHOTON_SPECTRUM"),
            "ICECUBE_ATMOSPHERIC_SHOWER_BACKGROUND": ("detector_background_covariate_only", "ICECUBE_TRACK_NEUTRINO"),
            "LOCAL_DETECTOR_MEDIUM": ("detector_calibration_only", "ICECUBE_IN_ICE_OPTICAL_CALIBRATION"),
        }
        context_domain = data.get("context_domain")
        require(context_domain not in context_domains, "environment context_domain is invalid")
        expected_role, expected_route = context_domains[context_domain]
        require(use.get("role") != expected_role, "environment use role does not match context_domain")
        require(use.get("direct_cosmological_likelihood") is not False, "environment data cannot enter cosmological likelihood directly")
        links = data.get("linked_observations")
        require(not isinstance(links, list) or not links, "linked_observations must be non-empty")
        for index, link in enumerate(links):
            require(not isinstance(link, dict), f"linked_observations[{index}] must be an object")
            require(not nonempty(link.get("id")), f"linked_observations[{index}].id is required")
            require(link.get("route_id") != expected_route, f"linked_observations[{index}] route mismatch")
            require(link.get("site_id") != instrument["site_id"], f"linked_observations[{index}] site mismatch")
            linked_window = link.get("time_window")
            require(not isinstance(linked_window, dict) or not valid_utc(linked_window.get("start_utc")) or not valid_utc(linked_window.get("end_utc")), f"linked_observations[{index}] UTC window invalid")
            overlap_start = max(window["start_utc"], linked_window["start_utc"])
            overlap_end = min(window["end_utc"], linked_window["end_utc"])
            require(overlap_end <= overlap_start, f"linked_observations[{index}] has no time overlap")

    require(use.get("mutates_raw_data") is not False, "mutates_raw_data must be false")
    require(use.get("updates_priors") is not False, "updates_priors must be false")
    require(use.get("updates_parameters") is not False, "updates_parameters must be false")
    require(use.get("promotes_claim") is not False, "promotes_claim must be false")
    boundary = data["epistemic_boundary"]
    require(not isinstance(boundary, dict) or boundary.get("claim_allowed") is not False, "claim_allowed must remain false")
    require(not nonempty(boundary.get("unresolved")), "epistemic_boundary.unresolved is required")
    return {"status": "PASS_STRUCTURAL_ONLY", "route_id": route, "evidence_state": state, "claim_allowed": False, "science_validated": False}


def canonical_json_sha256(data: dict[str, Any]) -> str:
    raw = json.dumps(data, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    try:
        data = json.loads(args.manifest.read_text(encoding="utf-8"))
        receipt = validate_manifest(data)
        receipt["manifest_id"] = data["manifest_id"]
        receipt["manifest_sha256"] = canonical_json_sha256(data)
    except (OSError, json.JSONDecodeError, ManifestError, KeyError) as exc:
        print(json.dumps({"status": "FAIL", "error": str(exc)}, ensure_ascii=False, sort_keys=True))
        return 2
    output = json.dumps(receipt, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(output, encoding="utf-8")
    print(output, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
