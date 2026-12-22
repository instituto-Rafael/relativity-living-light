"""Additive event history and covariance diagnostics, no cosmological binding."""
import math
from dataclasses import dataclass
from .orbital_perturbations_v1 import positive,vec
from .orbital_dynamics_v2 import verlet
@dataclass(frozen=True)
class Source:
    id: str
    mass: float
    position: tuple
    velocity: tuple
    def __post_init__(self):
        if not self.id: raise ValueError("source id")
        positive(self.mass)
        object.__setattr__(self,"position",vec(self.position))
        object.__setattr__(self,"velocity",vec(self.velocity))
@dataclass(frozen=True)
class Event:
    id: str
    epoch: float
    parents: tuple
    successor: Source
    def __post_init__(self):
        object.__setattr__(self,"parents",tuple(self.parents))
        if not self.id or not math.isfinite(self.epoch) or not self.parents or len(set(self.parents))!=len(self.parents): raise ValueError("event")
def replay(initial,events,epoch):
    initial=tuple(initial); events=tuple(events)
    if not math.isfinite(epoch): raise ValueError("epoch")
    active={s.id:s for s in initial}; seen=set(active); ids=set()
    if len(active)!=len(initial): raise ValueError("duplicate source")
    last=-math.inf
    for event in events:
        if event.epoch<last or event.id in ids: raise ValueError("event ordering")
        last=event.epoch; ids.add(event.id)
        if event.epoch>epoch: break
        if event.successor.id in seen or not all(p in active for p in event.parents): raise ValueError("lineage")
        for p in event.parents: del active[p]
        active[event.successor.id]=event.successor; seen.add(event.successor.id)
    return tuple(active[k] for k in sorted(active))
def convergence(m,p,v,dt):
    q,w=verlet(m,p,v,dt)
    r,u=verlet(m,p,v,dt/2); r,u=verlet(m,r,u,dt/2)
    return {"position_delta_m":max(math.dist(a,b) for a,b in zip(q,r)),"velocity_delta_m_s":max(math.dist(a,b) for a,b in zip(w,u))}
def covariance_chi2(residual,covariance):
    r=tuple(residual); c=tuple(map(tuple,covariance)); n=len(r)
    if not n or len(c)!=n or any(len(row)!=n for row in c): raise ValueError("shape")
    if not all(math.isfinite(x) for x in r) or not all(math.isfinite(x) for row in c for x in row): raise ValueError("finite")
    L=[[0.]*n for _ in r]
    for i in range(n):
        for j in range(i+1):
            if not math.isclose(c[i][j],c[j][i],rel_tol=1e-12,abs_tol=0): raise ValueError("symmetry")
            x=c[i][j]-sum(L[i][k]*L[j][k] for k in range(j))
            L[i][j]=math.sqrt(positive(x)) if i==j else x/L[j][j]
    y=[]
    for i in range(n): y.append((r[i]-sum(L[i][j]*y[j] for j in range(i)))/L[i][i])
    return sum(x*x for x in y)
