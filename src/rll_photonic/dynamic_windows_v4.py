"""Prescribed quasi-static ray histories, not self-consistent ray tracing or GRMHD.
Time coordinates use local relative epochs; one observed frequency per history.
Geometry arrival map is affine per interval, frequency ratio from its slope.
Plasma excess group delay and transferred Stokes are interpolated at endpoints.
Fluence is pushed forward conservatively; no medium emission or moving-medium
frequency conversion. Every result is a bounded numerical model, not a fit.
"""
from dataclasses import dataclass
import math, cmath
from .causal_chain_v2 import scalar, checked, stokes, transfer
from .spectral_windows_v3 import SourceWindow, Mode, vec, dot, cross, add, radius
from .causal_column import C,G

@dataclass(frozen=True)
class Knot:
    emission_s: float
    vacuum_arrival_s: float
    magnification: float
    layers: tuple = ()


def dynamic_window(source, knots, nu_hz, start_s, end_s):
    """Exact integral of piecewise-linear endpoint intensity in vacuum-arrival
    time, mapped by a piecewise-affine group arrival clock. Knots are prescribed
    at emission epochs, layers already frequency-bound in their local frames.
    Not an exact solution for a continuously evolving medium. Reject folds,
    missing source coverage, and medium emission; no extrapolation.
    """
    source.validate();nu=scalar(nu_hz,'nu',0,strict=True)
    lo=scalar(start_s,'start');hi=scalar(end_s,'end',lo)
    if len(knots)<2:raise ValueError('TOKEN_VAZIO_HISTORY')
    times=[];geom=[];delays=[];mus=[]
    for k in knots:
        times.append(scalar(k.emission_s,'emission'))
        geom.append(scalar(k.vacuum_arrival_s,'vacuum_arrival',0))
        mus.append(scalar(k.magnification,'magnification',0))
        if any(l.j_i_per_m!=0 for l in k.layers):raise ValueError('OUT_OF_DOMAIN_EMISSIVITY')
        delays.append(transfer((1,0,0,0),k.layers,nu)['excess_delay_observer_s'])
    if times[0]>source.t0 or times[-1]<source.t1:raise ValueError('TOKEN_VAZIO_SOURCE_COVERAGE')
    arrival=[checked(a+b,'arrival') for a,b in zip(geom,delays)]
    terms=[];ledger=[]
    for j in range(len(knots)-1):
        dt=times[j+1]-times[j];dv=geom[j+1]-geom[j];da=arrival[j+1]-arrival[j]
        if min(dt,dv,da)<=0:raise ValueError('OUT_OF_DOMAIN_NONMONOTONE_CLOCK')
        g=scalar(dt/dv,'g',0,strict=True)
        # Quasi-static prescription: no caustic in time, bound the delay gradient.
        ratio=scalar(da/dv,'group_clock_ratio',.5,2)
        active=source.nu0<=nu/g<source.nu1
        left=max(0.,(source.t0-times[j])/dt,(lo-arrival[j])/da)
        right=min(1.,(source.t1-times[j])/dt,(hi-arrival[j])/da)
        if not active or right<=left:continue
        s0=stokes(tuple(checked(x*g**3,'redshift') for x in source.s))
        a,b=[stokes(tuple(checked(x*mus[k],'magnification') for x in transfer(s0,knots[k].layers,nu)['stokes'])) for k in (j,j+1)]
        # Integrate linear endpoint Stokes using convex weights, avoiding subtraction.
        mid=(left+right)/2;w=checked(dv*(right-left),'vacuum_interval')
        y=stokes(tuple(checked(w*((1-mid)*x+mid*z),'fluence') for x,z in zip(a,b)))
        terms.append(y);ledger.append(dict(interval=j,g=g,group_clock_ratio=ratio,arrival_s=(arrival[j],arrival[j+1]),fluence=y))
    return dict(fluence_density=stokes(tuple(checked(math.fsum(y[i] for y in terms),'sum') for i in range(4))),segments=ledger,arrival_knots_s=arrival,claim_allowed=False)


def band_cells(cells):
    """Integrate explicit piecewise-constant spectral fluence cells. No implicit
    interpolation, omitted channel, or overlap. Cell=(lo,hi,Stokes)."""
    if not cells:raise ValueError('TOKEN_VAZIO_SPECTRAL_CELLS')
    rows=[];prev=None
    for lo,hi,s in cells:
        lo=scalar(lo,'nu_lo',0,strict=True);hi=scalar(hi,'nu_hi',lo,strict=True)
        if prev is not None and lo!=prev:raise ValueError('OUT_OF_DOMAIN_SPECTRAL_GAP_OR_OVERLAP')
        prev=hi;rows.append(tuple(checked(x*(hi-lo),'band_integral') for x in stokes(s)))
    return stokes(tuple(checked(math.fsum(r[i] for r in rows),'band_sum') for i in range(4)))


def mode_integral_stable(mode:Mode,t0,t1,delay=0.):
    a,f,tau,p=mode.params();d=scalar(delay,'delay',0);l=scalar(t0,'start');r=scalar(t1,'end',l)
    if r<=d:return 0.
    # Preserve the input window width when subtracting a distant epoch.
    l=max(l,d);width=r-l;u=l-d
    q=complex(-1/tau,2*math.pi*f);z=q*width
    if abs(z)<.01:
        term=1+0j;factor=term
        for n in range(1,12):term*=z/(n+1);factor+=term
        integ=width*factor
    else:integ=(cmath.exp(z)-1)/q
    return checked((a*cmath.exp(complex(-u/tau,2*math.pi*f*u+p))*integ).real,'stable_integral')


def quadrant_interval(dnu,dt,enu,et):
    """Classify only when both deterministic error intervals exclude zero."""
    if any(x is None for x in (dnu,dt,enu,et)):return 'TOKEN_VAZIO_OBSERVABLE_OR_UNCERTAINTY'
    x=scalar(dnu,'dnu');y=scalar(dt,'dt');ex=scalar(enu,'enu',0);ey=scalar(et,'et',0)
    if abs(x)<=ex or abs(y)<=ey:return 'BOUNDARY_UNRESOLVED'
    return ('BLUE' if x>0 else 'RED')+'_'+('LATE' if y>0 else 'EARLY')


def weak_clock_rate(phi_m2_s2,v_m_s):
    """Leading weak-field slow-motion proper time, static Newtonian potential
    with zero at infinity. Explicitly not a dynamic metric or horizon model."""
    p=scalar(phi_m2_s2,'potential',-1e-4*C*C,0)/C**2
    v=scalar(v_m_s,'speed',0,.01*C)/C
    return 1+p-v*v/2


def nbody_step(masses,positions,velocities,dt,min_distance):
    """Newtonian kick-drift-kick for point masses. No collision/merger model.
    Reject close encounters along straight numerical drift and relativistic domain.
    Inputs SI; use relative positions to avoid loss of precision."""
    n=len(masses)
    if not 2<=n<=64 or len(positions)!=n or len(velocities)!=n:raise ValueError('OUT_OF_DOMAIN_BODY_COUNT')
    m=[scalar(x,'mass',0,strict=True) for x in masses];r=[vec(x) for x in positions];v=[vec(x) for x in velocities]
    h=scalar(dt,'dt');limit=scalar(min_distance,'min_distance',0,strict=True)
    def forces(r,v):
        if any(math.hypot(*x)>=.01*C for x in v):raise ValueError('OUT_OF_DOMAIN_SPEED')
        a=[[0.,0.,0.] for _ in m];pot=[0.]*n
        for i in range(n):
            for j in range(i+1,n):
                d=add(r[j],r[i],-1);R=math.hypot(*d)
                if R<=limit:raise ValueError('BLOCKED_CLOSE_ENCOUNTER')
                pot[i]+=G*m[j]/R/C**2;pot[j]+=G*m[i]/R/C**2
                for k in range(3):
                    a[i][k]+=G*m[j]/R**2*(d[k]/R);a[j][k]-=G*m[i]/R**2*(d[k]/R)
        if max(pot)>1e-4:raise ValueError('OUT_OF_DOMAIN_COMPACTNESS')
        return [vec(x) for x in a]
    a=forces(r,v);vh=[add(x,y,h/2) for x,y in zip(v,a)];rn=[add(x,y,h) for x,y in zip(r,vh)]
    for i in range(n):
        for j in range(i+1,n):
            d=add(r[j],r[i],-1);dr=add(add(rn[j],rn[i],-1),d,-1);den=dot(dr,dr)
            t=0 if den==0 else max(0.,min(1.,-dot(d,dr)/den))
            if math.hypot(*add(d,dr,t))<=limit:raise ValueError('BLOCKED_DRIFT_ENCOUNTER')
    a2=forces(rn,vh);vn=[add(x,y,h/2) for x,y in zip(vh,a2)];forces(rn,vn)
    return tuple(rn),tuple(vn)


def nbody_invariants(masses,r,v):
    if not len(masses)==len(r)==len(v) or not masses:raise ValueError('INVALID_BODY_COUNT')
    m=[scalar(x,'mass',0,strict=True) for x in masses];r=[vec(x) for x in r];v=[vec(x) for x in v]
    e=math.fsum(.5*mi*dot(vi,vi) for mi,vi in zip(m,v))-math.fsum(G*m[i]*m[j]/radius(add(r[j],r[i],-1)) for i in range(len(m)) for j in range(i+1,len(m)))
    p=tuple(checked(math.fsum(mi*vi[k] for mi,vi in zip(m,v)),'momentum') for k in range(3))
    h=tuple(checked(math.fsum(mi*cross(ri,vi)[k] for mi,ri,vi in zip(m,r,v)),'angular') for k in range(3))
    return checked(e,'energy'),p,h


def flat_worldline_knots(coordinate_times_s,positions_m,observer_m,first_arrival_s=0.):
    """Connect sampled moving-source trajectory to a static distant observer in
    flat spacetime. Each source segment is inertial; proper time exactly for
    that segment; arrival times are straight-line vacuum travel at the nodes.
    Between nodes the arrival map is affine approximation. No gravitational
    clock, lens, Shapiro delay, aberration, or radiative beaming prediction.
    """
    if len(coordinate_times_s)!=len(positions_m) or len(positions_m)<2:raise ValueError('TOKEN_VAZIO_WORLDLINE')
    t=[scalar(x,'coordinate_time') for x in coordinate_times_s];r=[vec(x) for x in positions_m];o=vec(observer_m)
    offset=scalar(first_arrival_s,'first_arrival',0);proper=0.;out=[Knot(0.,offset,1.)]
    for i in range(1,len(r)):
        dt=scalar(t[i]-t[i-1],'coordinate_interval',0,strict=True)
        dr=add(r[i],r[i-1],-1);speed=math.hypot(*dr)/dt
        beta=scalar(speed/C,'worldline_beta',0,.99)
        proper=checked(proper+dt*math.sqrt((1-beta)*(1+beta)),'proper_time')
        a=add(r[i],o,-1);b=add(r[i-1],o,-1);den=radius(a)+radius(b)
        # Difference of range norms without subtracting two large equal ranges.
        diff=dot(add(a,b),dr)/den
        increment=checked(dt+diff/C,'arrival_increment')
        if increment<=0:raise ValueError('OUT_OF_DOMAIN_NONMONOTONE_CLOCK')
        out.append(Knot(proper,checked(out[-1].vacuum_arrival_s+increment,'arrival'),1.))
    return tuple(out)
