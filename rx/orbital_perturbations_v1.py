"""Opt-in SI orbital perturbations and spectroscopic reference. No RLL claim."""
import math
G=6.67430e-11
C=299792458.0
CLAIM_ALLOWED=False
def vec(v):
    v=tuple(map(float,v))
    if len(v)!=3 or not all(map(math.isfinite,v)): raise ValueError("finite 3-vector required")
    return v
def positive(x):
    if not math.isfinite(x) or x<=0: raise ValueError("positive finite value required")
    return x
def dot(a,b): return sum(x*y for x,y in zip(a,b))
def norm(a): return math.hypot(*a)
def sub(a,b): return tuple(x-y for x,y in zip(a,b))
def axis_ratio(e):
    if not 0<=e<1: raise ValueError("bound ellipse required")
    return math.sqrt((1-e)*(1+e))
def ellipse(a,e,nu):
    l=axis_ratio(e)
    return positive(a)*l*l/(1+e*math.cos(nu))
def gravity(mu,r):
    r=vec(r); d=positive(norm(r))
    return tuple(-positive(mu)*x/d**3 for x in r)
def tidal(mu,r):
    r=vec(r); d=positive(norm(r)); n=tuple(x/d for x in r)
    return tuple(tuple(positive(mu)/d**3*(3*n[i]*n[j]-(i==j)) for j in range(3)) for i in range(3))
def third_body(mu,r,R):
    r,R=vec(r),vec(R)
    return sub(gravity(mu,sub(r,R)),gravity(mu,tuple(-x for x in R)))
def j2(mu,r,radius,J2):
    r=vec(r); d=positive(norm(r)); q=5*(r[2]/d)**2
    f=1.5*positive(mu)*J2*positive(radius)**2/d**5
    return tuple(f*x*(q-(3 if i==2 else 1)) for i,x in enumerate(r))
def pn1(mu,r,v):
    r,v=vec(r),vec(v); d=positive(norm(r)); mu=positive(mu)
    if mu/(d*C*C)>0.01 or norm(v)/C>0.1: raise ValueError("outside weak-field slow-motion domain")
    return tuple(mu/(C*C*d**3)*((4*mu/d-dot(v,v))*x+4*dot(r,v)*y) for x,y in zip(r,v))
def compose(mu,r,v,third=(),oblateness=None,relativistic=False):
    parts={"newton":gravity(mu,r)}
    for i,(m,R) in enumerate(third): parts["third_"+str(i)]=third_body(m,r,R)
    if oblateness is not None: parts["j2"]=j2(mu,r,*oblateness)
    if relativistic: parts["1pn_test_particle"]=pn1(mu,r,v)
    return tuple(sum(p[i] for p in parts.values()) for i in range(3)),parts
def rv_amplitude(period,star,planet,e,inclination):
    if not 0<=inclination<=math.pi: raise ValueError("inclination")
    return (2*math.pi*G/positive(period))**(1/3)*positive(planet)*math.sin(inclination)/( (positive(star)+planet)**(2/3)*axis_ratio(e))
def mass_from_rv(K,period,star,e,inclination):
    positive(K); positive(star)
    if not 0<inclination<math.pi: raise ValueError("mass not identifiable")
    lo,hi=0.,star
    for _ in range(128):
        if rv_amplitude(period,star,hi,e,inclination)>=K: break
        hi*=2
    else: raise ValueError("mass bracket unavailable")
    for _ in range(128):
        mid=(lo+hi)/2
        if rv_amplitude(period,star,mid,e,inclination)<K: lo=mid
        else: hi=mid
    return (lo+hi)/2
def spectral_shift(v_rad,phi_emit,phi_obs):
    if abs(v_rad)>=0.1*C or max(abs(phi_emit),abs(phi_obs))>=0.01*C*C: raise ValueError("weak-field domain")
    return v_rad/C+(phi_obs-phi_emit)/C**2
def lens_deflection(mu,impact):
    return 4*positive(mu)/(C*C*positive(impact))
def classify(mu,r,v):
    r,v=vec(r),vec(v)
    energy=dot(v,v)/2-positive(mu)/positive(norm(r))
    return {"orbit":"BOUND" if energy<0 else "UNBOUND_OR_PARABOLIC","claim_allowed":False}
