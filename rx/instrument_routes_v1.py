"""Explicit observation dispatch; no automatic likelihood or physical inference."""
import math
from . import orbital_dynamics_v2 as d, multiscale_fields_v3 as f, evolving_sources_v4 as l, orbital_perturbations_v1 as o
from .region_router import classify_region
ROUTES={
    "RV": (d.rv_curve, "m/s", "G1", ["K","e","nu","omega"]),
    "TRANSIT": (d.transit_depth, "1", "G1", ["rp","rs"]),
    "ASTROMETRY": (d.astrometric_angle, "rad", "G1", ["a","star","planet","distance"]),
    "PLASMA": (f.plasma_frequency, "Hz", "G4", ["ne"]),
    "LENS": (l.einstein_angle, "rad", "G6", ["mass","dl","ds","dls"]),
    "SPECTRUM": (o.spectral_shift, "1", "G2", ["v_rad","phi_emit","phi_obs"]),
}
def predict(route,parameters,region):
    if route not in ROUTES: raise ValueError("unknown route")
    fn,unit,regime,keys=ROUTES[route]
    context=classify_region(region)
    if regime not in context["regimes"]: raise ValueError("incompatible regime")
    if set(parameters)!=set(keys): raise ValueError("explicit variable contract")
    if "G3" in context["regimes"]:
        raise ValueError("strong gravity requires a separate validated operator")
    if not all(isinstance(x,(int,float)) and not isinstance(x,bool) and math.isfinite(x) for x in parameters.values()):
        raise ValueError("finite numeric parameters required")
    value=fn(**parameters)
    if not math.isfinite(value): raise ValueError("nonfinite prediction")
    return {"value":value,"unit":unit,"route":route,"claim_allowed":False,"likelihood_binding":False}
