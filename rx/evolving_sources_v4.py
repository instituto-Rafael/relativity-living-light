"""Reference event budgets and weak-field thin-lens diagnostics; SI."""
import math
from .orbital_perturbations_v1 import G,C,vec,positive,norm
def merger_budget(m1,m2,v1,v2,ejecta_mass,ejecta_momentum,radiated_energy,radiated_momentum):
    m1,m2=map(positive,(m1,m2)); v1,v2=vec(v1),vec(v2)
    pe,pr=vec(ejecta_momentum),vec(radiated_momentum)
    if not all(math.isfinite(x) and x>=0 for x in (ejecta_mass,radiated_energy)): raise ValueError("loss")
    if norm(pr)>radiated_energy/C*(1+1e-12): raise ValueError("radiation momentum")
    rem=positive(m1+m2-ejecta_mass-radiated_energy/C**2)
    p=tuple(m1*x+m2*y-z-w for x,y,z,w in zip(v1,v2,pe,pr))
    return rem,tuple(x/rem for x in p)
def schwarzschild_radius(mass):
    return 2*G*positive(mass)/C**2
def point_lens(mass,impact):
    mu=G*positive(mass); b=positive(impact)
    if mu/(b*C**2)>.01: raise ValueError("weak field only")
    return 4*mu/(b*C**2)
def einstein_angle(mass,dl,ds,dls):
    return math.sqrt(4*G*positive(mass)/C**2*positive(dls)/(positive(dl)*positive(ds)))
def point_images(beta,theta_e):
    t=positive(theta_e)
    if not math.isfinite(beta): raise ValueError("beta")
    d=math.hypot(beta,2*t)
    return ((beta+d)/2,(beta-d)/2)
def fermat_delay(theta,beta,theta_e,dl,ds,dls,zl):
    t=positive(theta_e)
    if not all(math.isfinite(x) for x in (theta,beta,zl)) or theta==0 or zl<0: raise ValueError("domain")
    return (1+zl)*positive(dl)*positive(ds)/(C*positive(dls))*(.5*(theta-beta)**2-t*t*math.log(abs(theta)/t))
