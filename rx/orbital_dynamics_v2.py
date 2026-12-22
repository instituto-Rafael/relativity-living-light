"""Opt-in Newtonian dynamics and observation operators; SI, no RLL claim."""
import math
from .orbital_perturbations_v1 import G,C,vec,positive,dot,norm,sub,axis_ratio
def accelerations(masses,positions):
    p=tuple(map(vec,positions)); m=tuple(map(positive,masses))
    if len(p)!=len(m) or not m: raise ValueError("body count")
    a=[[0.,0.,0.] for _ in m]
    for i in range(len(m)):
        for j in range(i+1,len(m)):
            d=sub(p[j],p[i]); f=G/positive(norm(d))**3
            for k in range(3):
                a[i][k]+=f*m[j]*d[k]; a[j][k]-=f*m[i]*d[k]
    return tuple(map(tuple,a))
def verlet(masses,positions,velocities,dt):
    p=tuple(map(vec,positions)); v=tuple(map(vec,velocities)); m=tuple(masses)
    if len(p)!=len(v) or not math.isfinite(dt) or dt==0: raise ValueError("state or step")
    a=accelerations(m,p)
    q=tuple(tuple(x+dt*y+.5*dt*dt*z for x,y,z in zip(r,u,b)) for r,u,b in zip(p,v,a))
    b=accelerations(m,q)
    w=tuple(tuple(x+.5*dt*(y+z) for x,y,z in zip(u,f,g)) for u,f,g in zip(v,a,b))
    return q,w
def energy(masses,positions,velocities):
    m=tuple(map(positive,masses)); p=tuple(map(vec,positions)); v=tuple(map(vec,velocities))
    if not len(m)==len(p)==len(v): raise ValueError("body count")
    return sum(.5*x*dot(u,u) for x,u in zip(m,v))-sum(G*m[i]*m[j]/positive(norm(sub(p[i],p[j]))) for i in range(len(m)) for j in range(i+1,len(m)))
def peters_rates(m1,m2,a,e):
    m1,m2,a=map(positive,(m1,m2,a)); l=axis_ratio(e)
    f=G**3*m1*m2*(m1+m2)/C**5
    return (-64/5*f/a**3*(1+73/24*e**2+37/96*e**4)/l**7,-304/15*f/a**4*e*(1+121/304*e**2)/l**5)
def transit_depth(rp,rs):
    q=positive(rp)/positive(rs)
    if q>1: raise ValueError("small occulting body domain")
    return q*q
def astrometric_angle(a,star,planet,distance):
    return positive(a)*positive(planet)/(positive(star)+planet)/positive(distance)
def rv_curve(K,e,nu,omega,offset=0):
    axis_ratio(e)
    return positive(K)*(math.cos(nu+omega)+e*math.cos(omega))+offset
def resonance_angle(p,q,longitude_outer,longitude_inner,periapse):
    if not isinstance(p,int) or not isinstance(q,int) or p<=q or q<=0: raise ValueError("p>q>0")
    x=p*longitude_outer-q*longitude_inner-(p-q)*periapse
    return math.atan2(math.sin(x),math.cos(x))
def gaussian_diagonal_chi2(observed,predicted,sigma):
    o,p,s=map(tuple,(observed,predicted,sigma))
    if not len(o)==len(p)==len(s) or not o: raise ValueError("shape")
    if not all(math.isfinite(x) for x in o+p): raise ValueError("nonfinite")
    return sum(((x-y)/positive(z))**2 for x,y,z in zip(o,p,s))
