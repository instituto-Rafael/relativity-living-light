#!/usr/bin/env python3
"""Exploratory image analysis, not thermal polarimetry or historical proof."""
import argparse, hashlib, json, math, pathlib
import numpy as np
from PIL import Image, ImageOps

CHANNELS = ('R','G','B','C','M','Y','K_CMYK','BK','L')
METHODS = {'nearest':Image.Resampling.NEAREST,'linear':Image.Resampling.BILINEAR,'bicubic':Image.Resampling.BICUBIC}

def layers(rgb):
    r,g,b = np.moveaxis(np.asarray(rgb, dtype=np.float64)/255, -1, 0)
    k = 1-np.maximum.reduce([r,g,b]); den = 1-k
    cmy = [np.divide(1-v-k,den,out=np.zeros_like(k),where=den>0) for v in (r,g,b)]
    l = .2126*r+.7152*g+.0722*b
    return dict(zip(CHANNELS,(r,g,b,*cmy,k,1-l,l)))

def spectrum(a, mask):
    a = np.where(mask,a-a[mask].mean(),0)
    f = np.fft.fft2(a); f[0,0]=0
    return f

def describe(f):
    n,m=f.shape; y,x=np.meshgrid(np.fft.fftfreq(n),np.fft.fftfreq(m),indexing='ij')
    p=abs(f)**2; total=float(p.sum())
    if total<=1e-20: return {'energy':total,'entropy':None,'axes':None,'group':None}
    q=p[p>0]/total; angle=np.arctan2(y,x)
    sectors=np.floor((angle+math.pi/8)/(math.pi/4)).astype(int)%8
    e=np.bincount(sectors.ravel(),weights=p.ravel(),minlength=8)/total
    axes=e[:4]+e[4:]; order=np.sort(axes)
    # Four opposite direction pairs plus ambiguous, threshold is exploratory.
    group=int(np.argmax(axes)) if order[-1]-order[-2]>=.10 else 4
    return {'energy':total,'entropy':float(-np.sum(q*np.log2(q))/np.log2(n*m-1)), 'sectors':e.tolist(),'axes':axes.tolist(),'group':group}

def similarity(f,g):
    den=float(np.linalg.norm(f)*np.linalg.norm(g))
    return float(abs(np.vdot(f,g))/den) if den>1e-20 else None

def analyze(tile, orientations, epsilon, method):
    n=tile.width; yy,xx=np.indices((n,n)); mask=(xx-(n-1)/2)**2+(yy-(n-1)/2)**2<=(n/2-2)**2
    base={k:spectrum(v,mask) for k,v in layers(tile).items()}
    out=[]
    for i in range(orientations):
        for offset in ((0,-epsilon,epsilon) if epsilon else (0,)):
            angle=360*i/orientations+offset
            rot=tile.rotate(angle,resample=METHODS[method]); fs={k:spectrum(v,mask) for k,v in layers(rot).items()}
            out.append({'angle_deg':angle,'channels':{k:{**describe(f),'similarity_to_base':similarity(base[k],f)} for k,f in fs.items()},'rgb_pair_similarity':{a+b:similarity(fs[a],fs[b]) for a,b in [('R','G'),('R','B'),('G','B')]}})
    return out

def selftest():
    n=32; mask=np.ones((n,n),dtype=bool); x=np.arange(n)
    stripe=np.tile(np.cos(2*np.pi*4*x/n),(n,1)); f=spectrum(stripe,mask)
    assert describe(f)['group']==0
    assert describe(spectrum(stripe.T,mask))['group']==2
    assert describe(spectrum(np.ones((n,n)),mask))['group'] is None
    assert abs(similarity(f,f)-1)<1e-12
    assert abs(similarity(f,spectrum(stripe.T,mask)))<1e-12
    a=layers(np.array([[[0,0,0],[255,255,255],[255,0,0]]],dtype=np.uint8))
    assert a['K_CMYK'].tolist()==[[1.,0.,0.]] and a['M'].tolist()==[[0.,0.,1.]]
    assert len(analyze(Image.new('RGB',(32,32)),2,.1,'linear'))==6
    print('PASS_SCOPED: 7 synthetic assertions; no archaeological validation')

def main():
    p=argparse.ArgumentParser(); p.add_argument('image',nargs='?',type=pathlib.Path); p.add_argument('--output',type=pathlib.Path); p.add_argument('--tile',type=int,default=128); p.add_argument('--orientations',type=int,choices=(2,4,6,8),default=4); p.add_argument('--epsilon',type=float,default=0); p.add_argument('--method',choices=METHODS,default='linear'); p.add_argument('--max-tiles',type=int,default=8); p.add_argument('--selftest',action='store_true'); args=p.parse_args()
    if args.selftest: selftest(); return
    if not args.image or not args.output or args.tile<16 or args.tile>512 or args.tile&(args.tile-1) or not math.isfinite(args.epsilon) or not 0<=args.epsilon<=10 or args.max_tiles<1: p.error('invalid input or parameters')
    raw=args.image.read_bytes(); im=ImageOps.exif_transpose(Image.open(args.image)).convert('RGB'); n=args.tile
    if min(im.size)<n: p.error('image smaller than native tile; no invented pixels')
    positions=[(x,y) for y in range(0,im.height-n+1,n) for x in range(0,im.width-n+1,n)]
    ids=np.linspace(0,len(positions)-1,min(args.max_tiles,len(positions)),dtype=int)
    result={'schema':'rll.archaeophotonic_fft.v1','source_sha256':hashlib.sha256(raw).hexdigest(),'source_bytes':len(raw),'size':im.size,'tile_size':n,'total_full_tiles':len(positions),'sampled_tiles':len(ids),'edge_tiles':'excluded','color_model':'encoded RGB; algebraic CMYK, BK=1-L; no ICC conversion or physical polarimetry','angular_group_rule':'four opposite axes plus ambiguous; exploratory margin 0.10','delta_p':None,'K_parameter':None,'claim_allowed':False,'method':args.method,'epsilon_deg':args.epsilon,'orientations':args.orientations,'tiles':[]}
    for i in ids:
        x,y=positions[i]; result['tiles'].append({'x':x,'y':y,'observations':analyze(im.crop((x,y,x+n,y+n)),args.orientations,args.epsilon,args.method)})
    with args.output.open('x',encoding='utf8') as f: json.dump(result,f,indent=2,allow_nan=False)
if __name__=='__main__': main()
