"""Separated local, galactic, FLRW tidal and plasma reference operators (SI)."""
import math
from .orbital_perturbations_v1 import G,C,vec,positive,dot,norm
QE=1.602176634e-19
ME=9.1093837139e-31
EPS0=8.8541878188e-12
KB=1.380649e-23
def cross(a,b):
    return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def osculating(mu,r,v):
    mu=positive(mu); r,v=vec(r),vec(v); d=positive(norm(r))
    h=cross(r,v); evec=tuple(x/mu-y/d for x,y in zip(cross(v,h),r))
    e=norm(evec); energy=dot(v,v)/2-mu/d
    return {"eccentricity":e,"eccentricity_vector":evec,"energy":energy,"angular_momentum":h,"semi_major":-mu/(2*energy) if energy<0 else None,"axis_ratio":math.sqrt((1-e)*(1+e)) if e<1 else None}
def perturbation_rates(mu,r,v,acc):
    mu=positive(mu); r,v,acc=vec(r),vec(v),vec(acc)
    h=cross(r,v); dh=cross(r,acc)
    de=tuple((x+y)/mu for x,y in zip(cross(acc,h),cross(v,dh)))
    return {"energy_rate":dot(v,acc),"angular_momentum_rate":dh,"eccentricity_vector_rate":de}
def disk_acceleration(mass,a,b,r):
    r=vec(r); mass,a,b=map(positive,(mass,a,b))
    z=math.hypot(r[2],b); d=(r[0]**2+r[1]**2+(a+z)**2)**1.5
    return tuple(-G*mass*x/d for x in (r[0],r[1],r[2]*(a+z)/z))
def spiral_planar(R,phi,t,amplitude,m,pitch,pattern_speed,R0):
    R,R0=positive(R),positive(R0)
    if not isinstance(m,int) or m<1 or not 0<abs(pitch)<math.pi/2: raise ValueError("spiral domain")
    k=m/math.tan(pitch); phase=m*(phi-pattern_speed*t)-k*math.log(R/R0)
    return (-amplitude*k*math.sin(phase)/R,amplitude*m*math.sin(phase)/R)
def flrw_tidal(r,H,q):
    r=vec(r)
    if not math.isfinite(H) or not math.isfinite(q): raise ValueError("finite background")
    return tuple(-q*H*H*x for x in r)
def lorentz(q_over_m,v,E,B):
    v,E,B=vec(v),vec(E),vec(B)
    if not math.isfinite(q_over_m) or norm(v)>=C: raise ValueError("domain")
    return tuple(q_over_m*(x+y) for x,y in zip(E,cross(v,B)))
def plasma_frequency(ne):
    return math.sqrt(positive(ne)*QE**2/(ME*EPS0))/(2*math.pi)
def electron_density(f):
    return (2*math.pi*positive(f))**2*ME*EPS0/QE**2
def thermal_pressure(n,T):
    return positive(n)*KB*positive(T)
