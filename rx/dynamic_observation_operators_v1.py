"""Conserved flat background candidate; no scientific promotion."""
import math
CLAIM_ALLOWED = False
C = 299792.458

def state(z, h0, om, os, zt, wt, radiation=9e-5):
    if not all(math.isfinite(x) for x in (z,h0,om,os,zt,wt,radiation)) or z < 0 or h0 <= 0 or wt <= 0 or min(om,os,radiation) < 0 or om+os+radiation > 1:
        raise ValueError("background domain")
    def f(x):
        t=(x-zt)/wt
        return math.exp(-max(t,0))/(1+math.exp(-abs(t)))
    u=1+z
    s=f(z)
    ds=u*s*(1-s)/wt
    rho=os*(s+(1-s)*u**3)
    p=-os*s-os*ds*(1-u**3)/3
    e2=om*u**3+radiation*u**4+1-om-os-radiation+rho
    if e2 <= 0:
        raise ValueError("nonpositive expansion")
    return h0*math.sqrt(e2),rho,p

def observe(z, params, rd, n=256):
    if not math.isfinite(rd) or rd<=0 or n<2 or n%2:
        raise ValueError("quadrature or ruler domain")
    h=state(z,*params)[0]
    step=z/n
    dm=C*step/3*sum((1 if i in (0,n) else 4 if i%2 else 2)/state(i*step,*params)[0] for i in range(n+1))
    dh=C/h
    dl=(1+z)*dm
    return {"H":h,"DM_over_rd":dm/rd,"DH_over_rd":dh/rd,"DV_over_rd":(z*dh*dm**2)**(1/3)/rd,"DL":dl,"mu":5*math.log10(dl)+25 if dl>0 else None}
