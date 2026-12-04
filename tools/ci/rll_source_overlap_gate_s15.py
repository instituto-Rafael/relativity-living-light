#!/usr/bin/env python3
"""Fail-closed source-lineage gate for prospective RLL multi-probe selections.

A structural metadata gate, NOT an observational likelihood nor a statement
about whether any paper has been independently reproduced.
"""
from __future__ import annotations
import argparse
import json
from pathlib import Path

SCHEMA = 'rll.science_source_lineage.s15'

class SourceOverlapError(ValueError):
    pass


def validate_manifest(data):
    if not isinstance(data,dict) or data.get('schema')!=SCHEMA or data.get('claim_allowed') is not False:
        raise SourceOverlapError('invalid source lineage schema or claim boundary')
    datasets=data.get('datasets')
    if not isinstance(datasets,list) or not datasets:
        raise SourceOverlapError('datasets must be nonempty')
    seen=set()
    for entry in datasets:
        if not isinstance(entry,dict):
            raise SourceOverlapError('dataset must be an object')
        ident=entry.get('id')
        if not isinstance(ident,str) or not ident or ident in seen:
            raise SourceOverlapError('missing or duplicate dataset ID')
        seen.add(ident)
        for key in ('source_kind','authority_ref','producer_locator','source_readiness','scientific_role'):
            if not isinstance(entry.get(key),str) or not entry[key].strip():
                raise SourceOverlapError('missing or untyped '+key)
        groups=entry.get('lineage_groups')
        if not isinstance(groups,list) or any(not isinstance(v,str) or not v.strip() or v != v.strip() for v in groups) or len(groups)!=len(set(groups)):
            raise SourceOverlapError('invalid lineage group list')
        if entry['source_readiness']=='STRUCTURAL_LIKELIHOOD_ONLY' and not groups:
            raise SourceOverlapError('structural fit requires explicit lineage groups')
        if entry.get('claim_allowed') is not False or entry.get('full_joint_covariance_proven') is not False:
            raise SourceOverlapError('unverified scientific promotion')
    risks=data.get('risk_evidence')
    if not isinstance(risks,list):
        raise SourceOverlapError('risk_evidence must be a list')
    for risk in risks:
        if not isinstance(risk,dict):
            raise SourceOverlapError('invalid risk record')
        refs=risk.get('sources')
        if (not isinstance(refs,list) or not refs
                or any(not isinstance(x,str) or x not in seen for x in refs)
                or len(refs)!=len(set(refs))):
            raise SourceOverlapError('unresolved or invalid risk reference')
        if not isinstance(risk.get('state'),str) or not risk['state']:
            raise SourceOverlapError('risk without typed state')
    return {d['id']:d for d in datasets}


def inspect(data,selected_ids=()):
    entries=validate_manifest(data)
    if isinstance(selected_ids,str):
        raise SourceOverlapError('selection must be a sequence, not a string')
    try:
        ids=list(selected_ids)
    except TypeError as exc:
        raise SourceOverlapError('selection must be iterable') from exc
    if any(not isinstance(i,str) for i in ids):
        raise SourceOverlapError('selection must contain dataset IDs')
    if len(ids)!=len(set(ids)):
        raise SourceOverlapError('duplicate selected dataset')
    if any(i not in entries for i in ids):
        raise SourceOverlapError('unknown selected dataset')
    blockers=[]
    for i in ids:
        if entries[i]['source_readiness']!='STRUCTURAL_LIKELIHOOD_ONLY':
            blockers.append({'kind':'DATA_NOT_READY_FOR_STRUCTURAL_FIT','source':i})
    for a in range(len(ids)):
        for b in range(a+1,len(ids)):
            shared=sorted(set(entries[ids[a]]['lineage_groups']) & set(entries[ids[b]]['lineage_groups']))
            if shared:
                blockers.append({'kind':'OVERLAPPING_SOURCE_SAMPLES_NO_VALIDATED_CROSS_COVARIANCE',
                                 'sources':[ids[a],ids[b]],'shared_lineage_groups':shared})
    return {'schema':'rll.science_source_overlap_gate.s15','selected':ids,
            'state':'BLOCKED' if blockers else 'PASS_SCOPED_LINEAGE_ONLY',
            'blockers':blockers,'claim_allowed':False,
            'scientific_fit_executed':False,'physical_validation': 'TOKEN_VAZIO_NOT_RUN'}


def main():
    p=argparse.ArgumentParser()
    p.add_argument('--manifest',required=True)
    p.add_argument('--select',action='append',default=[],help='Dataset ID to assess; repeated for a group')
    a=p.parse_args()
    try:
        manifest=json.loads(Path(a.manifest).read_text(encoding='utf-8'))
        result=inspect(manifest,a.select)
    except (ValueError,OSError,SourceOverlapError) as e:
        print(json.dumps({'state':'INVALID','error':str(e),'claim_allowed':False}));return 2
    print(json.dumps(result,sort_keys=True,indent=2))
    return 2 if result['state']=='BLOCKED' else 0

if __name__=='__main__': raise SystemExit(main())
