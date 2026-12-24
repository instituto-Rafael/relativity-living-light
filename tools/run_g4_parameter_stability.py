#!/usr/bin/env python3
"""Opt-in G4/G5 consumer: diagnostic only, no refit or likelihood mutation."""
from __future__ import annotations
import argparse
import hashlib
import json
from pathlib import Path
import sys
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from tools.parameter_stability import layered_energy, stability_snapshot

POLICY = dict(initial_step=.001, max_levels=12, derivative_tol=.001,
              rank_rtol=1e-7, rank_atol=1e-9)
BLOCKS = ('Pantheon', 'CC', 'DESI')
INPUTS = ('HZ_PATH', 'DESI_POINTS_PATH', 'DESI_COV_PATH',
          'PANTHEON_CATALOG', 'PANTHEON_COV', 'CONTRACT_PATH')


def digest(path):
    h = hashlib.sha256()
    with Path(path).open('rb') as f:
        for chunk in iter(lambda: f.read(1024*1024), b''):
            h.update(chunk)
    return h.hexdigest()


def read_json(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def canonical_json(obj):
    return json.dumps(obj, sort_keys=True, allow_nan=False)


def verify_binding(g4, g5, receipt_path, manifest_path):
    actual = read_json(manifest_path)
    expected = g5.build_manifest(receipt_path, g4.ROOT)
    if expected.get('state') != 'READY_G5_CANONICAL_BACKGROUND_LIKELIHOOD':
        raise ValueError('G5 prerequisite blocked')
    if not isinstance(actual.get('g4_receipt_path'), str) or not actual['g4_receipt_path']:
        raise ValueError('invalid receipt locator')
    # A relocated receipt is allowed only if the byte hash and all other fields agree.
    expected = {**expected, 'g4_receipt_path': actual['g4_receipt_path']}
    if canonical_json(actual) != canonical_json(expected):
        raise ValueError('G5 binding mismatch')
    root = g4.ROOT.resolve()
    required = {str(Path(getattr(g4, key)).relative_to(g4.ROOT)) for key in INPUTS}
    if len(required) != len(INPUTS) or set(actual['input_sha256']) != required:
        raise ValueError('input set mismatch')
    for name, sha in actual['input_sha256'].items():
        path = (root/name).resolve()
        if not path.is_relative_to(root) or digest(path) != sha:
            raise ValueError('input hash mismatch: '+name)
    return digest(receipt_path), digest(manifest_path), actual['executor_sha256']


def whiten_weighted(weighted, factor):
    # cho_factor contains unspecified entries outside the declared triangle.
    matrix, lower = factor
    triangular = np.tril(matrix) if lower else np.triu(matrix)
    return (triangular.T if lower else triangular) @ np.asarray(weighted, dtype=float)


def residual_blocks(g4, data, model, theta):
    c = g4.profiled_components(data, model, theta)
    blocks = (whiten_weighted(c['pantheon_weighted'], data.pantheon.cholesky),
              np.asarray(c['cc_weighted'])*data.cc.sigma,
              whiten_weighted(c['desi_weighted'], data.desi.cholesky))
    for name, vector, n in zip(BLOCKS, blocks, (data.pantheon.n,data.cc.n,data.desi.n), strict=True):
        if (vector.shape != (n,) or not np.all(np.isfinite(vector)) or
                not np.isclose(vector@vector,c[name],rtol=1e-9,atol=1e-9)):
            raise ValueError('canonical component mismatch: '+name)
    r = np.concatenate(blocks)
    if not np.isclose(r@r,c['total'],rtol=1e-9,atol=1e-9):
        raise ValueError('canonical total mismatch')
    return r


def diagnose(g4, data, receipt):
    rows = receipt['rows']
    if [row['model'] for row in rows] != list(g4.MODEL_ORDER):
        raise ValueError('model order mismatch')
    sizes = [data.pantheon.n,data.cc.n,data.desi.n]
    if data.n != receipt['datasets']['N_total'] or sum(sizes) != data.n:
        raise ValueError('coordinate count mismatch')
    group = np.repeat(np.arange(3),sizes)
    # All-survey layer overlaps the three survey layers: normalize coverage.
    masks = np.vstack([np.ones(data.n),*(group==i for i in range(3))])
    models = {}
    for row in rows:
        name = row['model']
        names = g4.parameter_names(name)
        theta = [row[key] for key in names]
        if any(isinstance(x,bool) or not isinstance(x,(int,float)) for x in theta):
            raise ValueError('invalid fit parameter')
        lo, hi = np.asarray(g4.bounds(name)).T
        evaluate = lambda p: residual_blocks(g4,data,name,p)
        r = evaluate(theta)
        if not np.isclose(r@r,row['chi2'],rtol=1e-9,atol=1e-8):
            raise ValueError('frozen fit mismatch: '+name)
        # No extrapolation through a rejected canonical domain: errors abort.
        result = stability_snapshot(evaluate,theta,lo,hi,**POLICY)
        layers = layered_energy(r,masks)
        models[name] = {'parameter_names':list(names),'theta':theta,
                        'bounds':np.column_stack([lo,hi]).tolist(),
                        'survey_chi2':{key:float(r[group==i]@r[group==i]) for i,key in enumerate(BLOCKS)},
                        'overlap_layers':{'labels':['ALL',*BLOCKS],**layers},
                        'diagnostic':result}
    return models


def build(g4,g5,receipt_path,manifest_path):
    before = verify_binding(g4,g5,receipt_path,manifest_path)
    receipt = read_json(receipt_path)
    points = receipt['method']['integration_points']
    if not isinstance(points,int) or isinstance(points,bool) or not 256 <= points <= 65536:
        raise ValueError('invalid integration resolution')
    data = g4.load_data(integration_points=points)
    models = diagnose(g4,data,receipt)
    if before != verify_binding(g4,g5,receipt_path,manifest_path):
        raise ValueError('binding changed during diagnostic')
    return {'schema':'rll.g4_parameter_stability_diagnostic.v1',
            'state':'MEASURED_SCOPED' if all(m['diagnostic']['settled'] for m in models.values()) else 'UNSETTLED_DIAGNOSTIC',
            'g4_receipt_sha256':before[0],'g5_manifest_sha256':before[1],
            'executor_sha256':before[2],'policy':POLICY,'models':models,
            'coordinate_basis':'canonical triangular whitening, survey blocks; not individual residual attribution',
            'domain':'canonical background box and evaluator; no additional DEC/tangent constraint',
            'limits':['local rank is scale/tolerance dependent','no posterior inference','pre/post checks are not atomic snapshot','DeltaP requires independent labels','no physical stability claim'],
            'likelihood_mutated':False,'claim_allowed':False}


def main():
    from tools import run_g4_background_tournament as g4
    from tools import build_g5_canonical_background_manifest as g5
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--g4-receipt',type=Path,required=True)
    p.add_argument('--g5-manifest',type=Path,required=True)
    p.add_argument('--output',type=Path,required=True)
    args = p.parse_args()
    try:
        if args.output.exists():
            raise ValueError('output already exists')
        report = build(g4,g5,args.g4_receipt,args.g5_manifest)
        encoded = json.dumps(report,indent=2,allow_nan=False)+'\n'
        args.output.parent.mkdir(parents=True,exist_ok=True)
        with args.output.open('x',encoding='utf-8') as f:
            f.write(encoded)
    except (ValueError,KeyError,TypeError,OSError,RuntimeError,np.linalg.LinAlgError) as exc:
        print('BLOCKED_PARAMETER_STABILITY: '+str(exc),file=sys.stderr)
        return 2
    print(report['state'])
    return 0 if report['state']=='MEASURED_SCOPED' else 3


if __name__ == '__main__':
    raise SystemExit(main())
