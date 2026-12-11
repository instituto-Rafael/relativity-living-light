#!/usr/bin/env python3
"""Additive V2: multiscale FFT and exploratory torus mapping, not physical inference."""
import argparse, cmath, hashlib, json, math
from pathlib import Path
import numpy as np
from PIL import Image, ImageOps
from rll_archaeophotonic_fft_v1 import layers, describe


def pool(a, s):
    h, w = a.shape
    if s < 1 or h % s or w % s:
        raise ValueError('scale must divide both axes')
    return a.reshape(h//s, s, w//s, s).mean(axis=(1, 3))


def transform(a):
    f = np.fft.fft2(a)
    inv = np.fft.ifft2(f)
    residual = float(np.max(np.abs(inv-a)))
    p = abs(f)**2
    err = abs(float(p.sum()/a.size)-float(np.sum(a*a)))
    f[0, 0] = 0
    return f, residual, err


def candidate(d):
    if d['axes'] is None:
        return None
    # Declared independent experimental model, not a port of RMRCTI.
    u = 2*math.pi*float(d['entropy'])
    v = 2*math.pi*max(d['axes'])
    c = 0.25*(1+0.35*math.cos(v))*cmath.exp(1j*u)
    root = cmath.sqrt(1-4*c)
    stable = min(abs(1+root), abs(1-root)) < 1
    # Peak grouping uses anisotropy; association may be induced by mapping.
    return {'u':u,'v':v,'c':[c.real,c.imag], 'peak':max(d['axes'])>=0.6,'stable_any':stable}


def delta(rows):
    p = [r['stable_any'] for r in rows if r['peak']]
    q = [r['stable_any'] for r in rows if not r['peak']]
    return {'peak_n':len(p),'nonpeak_n':len(q),'peak_stable':sum(p),'nonpeak_stable':sum(q),
            'delta_p':sum(p)/len(p)-sum(q)/len(q) if p and q else None}


def analyze(rgb, scales=(1,2,4)):
    result=[]
    for s in scales:
        for name,a in layers(rgb).items():
            f, inverse_error, parseval_error=transform(pool(a,s))
            d=describe(f)
            result.append({'scale':s,'channel':name,'inverse_error':inverse_error,
                           'parseval_error':parseval_error,'spectrum':d,'candidate':candidate(d)})
    return result


def selftest():
    a=np.arange(64,dtype=float).reshape(8,8)
    assert np.array_equal(pool(a,2),a.reshape(4,2,4,2).mean((1,3)))
    assert abs(pool(a,4).mean()-a.mean())<1e-12
    _,inv,err=transform(a); assert inv<1e-12 and err<1e-8
    assert candidate(describe(transform(np.ones((8,8)))[0])) is None
    assert delta([{'peak':True,'stable_any':True}])['delta_p'] is None
    rows=[{'peak':True,'stable_any':True},{'peak':False,'stable_any':False}]
    assert delta(rows)['delta_p']==1
    assert delta([dict(r,stable_any=not r['stable_any']) for r in rows])['delta_p']==-1
    rgb=np.repeat((a*4).astype('uint8')[...,None],3,axis=-1)
    out=analyze(rgb); assert len(out)==27
    assert max(r['inverse_error'] for r in out)<1e-12
    print('PASS_SCOPED: 9 assertions')


def main():
    p=argparse.ArgumentParser(); p.add_argument('image',nargs='?',type=Path)
    p.add_argument('--output',type=Path); p.add_argument('--tile',type=int,default=128)
    p.add_argument('--selftest',action='store_true'); args=p.parse_args()
    if args.selftest: selftest(); return
    n=args.tile
    if not args.image or not args.output or n<16 or n>512 or n%4: p.error('invalid arguments')
    raw=args.image.read_bytes()
    im=ImageOps.exif_transpose(Image.open(args.image)).convert('RGB')
    if min(im.size)<n: p.error('image smaller than native tile')
    x,y=(im.width-n)//2,(im.height-n)//2
    rows=analyze(np.asarray(im.crop((x,y,x+n,y+n))))
    out={'schema':'rll.archaeophotonic_fft.v2','source_sha256':hashlib.sha256(raw).hexdigest(),
         'tile':[x,y,n,n],'scales':[1,2,4],'sampling':'central native tile only',
         'candidate_model':'torus_v0: R=1,r=.35,complex_scale=.25,peak>=.6; not canonical RMRCTI',
         'K_parameter':None,'claim_allowed':False,'rows':rows,
         'descriptive_only':{str(s):delta([r['candidate'] for r in rows if r['scale']==s and r['channel'] in ('R','G','B') and r['candidate'] is not None]) for s in (1,2,4)}}
    with args.output.open('x') as f: json.dump(out,f,indent=2,allow_nan=False)


if __name__=='__main__': main()
