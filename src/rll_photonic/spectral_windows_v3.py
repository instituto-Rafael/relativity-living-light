"""V3 prescribed ray, rectangular source windows, Newtonian tides and typed modal response.
Not GRMHD, numerical relativity, lunar inversion or an observed fit.
"""
from dataclasses import dataclass
import math, cmath
from .causal_chain_v2 import scalar, checked, stokes, transfer, Path
from .causal_column import C,G

def overlap(a,b,c,d):
    a,b,c,d=(scalar(x,'window') for x in (a,b,c,d))
    if b<a or d<c: raise ValueError('OUT_OF_DOMAIN_WINDOW')
    return max(0.,min(b,d)-max(a,c))

@dataclass(frozen=True)
class SourceWindow:
    t0:float
    t1:float
    nu0:float
    nu1:float
    s:tuple
    def validate(self):
        scalar(self.t0,'start');scalar(self.t1,'end');scalar(self.nu0,'nu0',0,strict=True);scalar(self.nu1,'nu1',0,strict=True)
        if self.t1<=self.t0 or self.nu1<=self.nu0: raise ValueError('OUT_OF_DOMAIN_SOURCE_WINDOW')
        return stokes(self.s)

def window_response(source, path, g, nu, t0, t1):
    """Time integral of specific intensity times relative image magnification;
    no medium emission (needs solid angles and source history). Bands sampled at nu.
    Fixed path during window. g=nu_obs/nu_source; observer t relative to source epoch.
    """
    s=source.validate();g=scalar(g,'g',0,strict=True);nu=scalar(nu,'nu',0,strict=True)
    d=scalar(path.geometric_delay_s,'delay',0);mu=scalar(path.flux_magnification,'mu',0)
    if any(l.j_i_per_m!=0 for l in path.layers): raise ValueError('OUT_OF_DOMAIN_DYNAMIC_EMISSIVITY')
    r=transfer(tuple(checked(x*g**3,'redshift') for x in s),path.layers,nu)
    d=checked(d+r['excess_delay_observer_s'],'delay'); a=checked(source.t0/g+d,'arrival');b=checked(source.t1/g+d,'arrival')
    width=overlap(a,b,t0,t1) if source.nu0<=nu/g<source.nu1 else overlap(t0,t1,t0,t1)*0
    result=stokes(tuple(checked(x*mu*width,'fluence') for x in r['stokes']))
    return {'fluence_density':result,'arrival_s':(a,b),'delay_s':d,'observed_band_hz':(source.nu0*g,source.nu1*g),'claim_allowed':False}

def superpose(source, paths, g, nu, t0,t1):
    if not paths: raise ValueError('TOKEN_VAZIO_PATHS')
    rows=[window_response(source,p,g,nu,t0,t1) for p in paths]
    return stokes(tuple(checked(math.fsum(row['fluence_density'][j] for row in rows),'sum') for j in range(4)))

def quadrant(delta_nu,delta_t,eps_nu,eps_t):
    """Relative centroid shift and relative temporal centroid shift; not causality."""
    if delta_nu is None or delta_t is None: return 'TOKEN_VAZIO_MISSING_OBSERVABLE'
    x=scalar(delta_nu,'delta_nu');y=scalar(delta_t,'delta_t');a=scalar(eps_nu,'eps_nu',0);b=scalar(eps_t,'eps_t',0)
    if abs(x)<=a or abs(y)<=b:return 'BOUNDARY_UNRESOLVED'
    return ('BLUE' if x>0 else 'RED')+'_'+('LATE' if y>0 else 'EARLY')

def vec(v):
    if len(v)!=3:raise ValueError('INVALID_VECTOR')
    return tuple(scalar(x,'vector') for x in v)
def dot(a,b):return math.fsum(x*y for x,y in zip(a,b))
def cross(a,b):return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def add(a,b,k=1.):return tuple(checked(x+k*y,'vector') for x,y in zip(a,b))
def radius(r):
    return scalar(math.hypot(*r),'radius',0,strict=True)
def accel(mu,r):
    r=vec(r);mu=scalar(mu,'GM',0,strict=True);d=radius(r)
    return tuple(checked(-mu/d**2*(x/d),'accel') for x in r)
def tidal(mu,r):
    """Jacobian of acceleration in exterior point mass Newtonian field, s^-2."""
    r=vec(r);d=radius(r);mu=scalar(mu,'GM',0,strict=True);n=[x/d for x in r]
    return tuple(tuple(checked((mu/d**3)*(3*n[i]*n[j]-(i==j)),'tide') for j in range(3)) for i in range(3))
def orbit_invariants(mu,r,v):
    r=vec(r);v=vec(v);mu=scalar(mu,'GM',0,strict=True);d=radius(r)
    h=tuple(checked(x,'angular') for x in cross(r,v));energy=checked(dot(v,v)/2-mu/d,'energy')
    return energy,h

def step(mu,r,v,dt):
    r=vec(r);v=vec(v);dt=scalar(dt,'dt');a=accel(mu,r)
    vh=add(v,a,dt/2);rn=add(r,vh,dt);vn=add(vh,accel(mu,rn),dt/2)
    return rn,vn

def orbit_shift(v_los):
    """Exact SR radial Doppler for positive recession, not gravitational redshift."""
    beta=scalar(v_los,'v_los')/C
    if abs(beta)>=1:raise ValueError('OUT_OF_DOMAIN_VELOCITY')
    return math.sqrt((1-beta)/(1+beta))

def encounter_energy(m1,m2,v):
    """Newtonian relative kinetic energy, not emitted radiation/merger energy."""
    m1=scalar(m1,'mass1',0,strict=True);m2=scalar(m2,'mass2',0,strict=True);v=scalar(v,'relative_speed',0)
    if v>=.01*C:raise ValueError('OUT_OF_DOMAIN_NEWTONIAN_ENCOUNTER')
    return checked(.5*(min(m1,m2)/(1+min(m1,m2)/max(m1,m2)))*v*v,'encounter_energy')

DOMAINS={'SEISMIC_DISPLACEMENT':'m','GW_STRAIN':'1','OPTICAL_INTENSITY':'W m^-2 Hz^-1 sr^-1'}
@dataclass(frozen=True)
class Mode:
    domain:str
    amplitude:float
    frequency_hz:float
    tau_s:float
    phase:float=0.
    def params(self):
        if self.domain not in DOMAINS:raise ValueError('UNKNOWN_DOMAIN')
        a=scalar(self.amplitude,'amplitude');f=scalar(self.frequency_hz,'frequency',0,strict=True);tau=scalar(self.tau_s,'tau',0,strict=True);p=scalar(self.phase,'phase')
        if self.domain=='OPTICAL_INTENSITY':raise ValueError('OUT_OF_DOMAIN_SIGNED_OPTICAL_MODE')
        return a,f,tau,p
    def value(self,t,delay=0.):
        a,f,tau,p=self.params();u=scalar(t,'time')-scalar(delay,'delay',0)
        return 0. if u<0 else checked(a*math.exp(-u/tau)*math.cos(2*math.pi*f*u+p),'mode')
    def integral(self,t0,t1,delay=0.):
        a,f,tau,p=self.params();d=scalar(delay,'delay',0);t0=scalar(t0,'start');t1=scalar(t1,'end')
        if t1<t0:raise ValueError('OUT_OF_DOMAIN_WINDOW')
        l=max(0.,t0-d);r=max(0.,t1-d);q=complex(-1/tau,2*math.pi*f)
        return checked((a*cmath.exp(1j*p)*(cmath.exp(q*r)-cmath.exp(q*l))/q).real,'mode_integral')
    def quality(self):
        _,f,tau,_=self.params();return checked(math.pi*f*tau,'quality')

def modal_sum(modes,t,domain):
    if not modes:raise ValueError('TOKEN_VAZIO_MODES')
    if any(m.domain!=domain for m in modes):raise ValueError('INCOMPATIBLE_MODAL_DOMAINS')
    return checked(math.fsum(m.value(t) for m in modes),'modal_sum')
