"""RLL-PCL V2: scoped synthetic composition, not full GRMHD or an observational fit.
All physical inputs SI except explicitly named dimensionless variables.
No new RLL coupling: independent baseline transport operators only.
"""
from dataclasses import dataclass, replace
import math
from .causal_column import C,E,ME,MP,EPS0,MU0,KB,G,PC,Slab,slab_observables,plasma_frequency_hz


def scalar(x, name, lo=None, hi=None, strict=False):
    if x is None: raise ValueError(f'TOKEN_VAZIO_MISSING:{name}')
    if isinstance(x,bool) or not isinstance(x,(int,float)) or not math.isfinite(x):
        raise ValueError(f'INVALID_NONFINITE_OR_TYPE:{name}')
    if lo is not None and (x<=lo if strict else x<lo): raise ValueError(f'OUT_OF_DOMAIN:{name}')
    if hi is not None and x>hi: raise ValueError(f'OUT_OF_DOMAIN:{name}')
    return float(x)


def checked(x,name):
    if not math.isfinite(x): raise ValueError(f'NUMERICAL_NONFINITE:{name}')
    return x


def stokes(s):
    if len(s)!=4: raise ValueError('INVALID_STOKES_LENGTH')
    i,q,u,v=(scalar(x,'stokes') for x in s)
    if i<0 or math.hypot(q,u,v)>i*(1+2e-14): raise ValueError('UNPHYSICAL_STOKES')
    return i,q,u,v


@dataclass(frozen=True)
class Layer:
    slab: Slab
    g_to_observer: float # nu_obs / nu_local; proper-frame length, static prescribed screen
    local_frequency_hz: float # explicit cross-section/emissivity evaluation band
    j_i_per_m: float = 0.0 # local specific intensity emissivity per proper metre

    def metrics(self,nu_obs):
        g=scalar(self.g_to_observer,'g_to_observer',0,strict=True)
        nu=scalar(nu_obs,'nu_obs',0,strict=True)/g
        if not math.isclose(nu,scalar(self.local_frequency_hz,'local_frequency',0,strict=True),rel_tol=1e-12):
            raise ValueError('OUT_OF_DOMAIN_CROSS_SECTION_BAND')
        for k,v in vars(self.slab).items(): scalar(v,k)
        r=slab_observables(self.slab,nu)
        for k,v in r.items(): checked(v,k)
        scalar(self.j_i_per_m,'j_i_per_m',0)
        return r


def transfer(s_obs, layers, nu_obs):
    """Observer-equivalent specific intensity along one prescribed ray.
    Local unpolarized emissivity, scalar extinction, signed Faraday rotation;
    no dichroism, conversion, in-scattering or plasma-ray feedback.
    Excess local delay converted by 1/g; absolute vacuum travel supplied separately.
    """
    i,q,u,v=stokes(s_obs); scalar(nu_obs,'nu_obs',0,strict=True)
    taus=[]; delays=[]; angles=[]; dms=[]; rms=[]; hs=[]
    for layer in layers:
        r=layer.metrics(nu_obs); tau=r['tau']; g=layer.g_to_observer
        a=math.exp(-tau); theta=2*r['faraday_rad']
        esc=1.0 if tau==0 else -math.expm1(-tau)/tau
        added=checked(layer.j_i_per_m*layer.slab.length_m*g**3*esc,'emissivity')
        i,q,u,v=(a*i+added,a*(q*math.cos(theta)-u*math.sin(theta)),a*(q*math.sin(theta)+u*math.cos(theta)),a*v)
        i,q,u,v=stokes((i,q,u,v))
        taus.append(tau); delays.append(r['dispersion_s']/g); angles.append(r['faraday_rad'])
        dms.append(r['dm_pc_cm3']*g); rms.append(r['rm_rad_m2']*g*g); hs.append(r['neutral_h_column_m2'])
    total=lambda a:checked(math.fsum(a),'sum')
    return dict(stokes=(i,q,u,v),tau=total(taus),transmission=math.exp(-total(taus)),
                excess_delay_observer_s=total(delays),faraday_rad=total(angles),
                dm_effective_pc_cm3=total(dms),rm_effective_rad_m2=total(rms),neutral_H_m2=total(hs),claim_allowed=False)


def pulse_relative(t_since_reference_s, arrival_delay_s, duration_source_s, g_source):
    """Relative observer epoch required: avoid adding small pulses to huge cosmic ages."""
    t=scalar(t_since_reference_s,'relative_time'); d=scalar(arrival_delay_s,'arrival_delay',0)
    w=scalar(duration_source_s,'duration',0,strict=True)/scalar(g_source,'g_source',0,strict=True)
    return 1.0 if 0<=t-d<w else 0.0


@dataclass(frozen=True)
class Path:
    geometric_delay_s: float # relative to common observer reference, includes gravity if supplied
    flux_magnification: float
    layers: tuple


def unresolved_pulse(t, duration, g_source, nu_obs, paths):
    """Relative source flux only. Reject medium emissivity (needs image solid angle)."""
    terms=[]; ledger=[]
    for p in paths:
        if any(l.j_i_per_m!=0 for l in p.layers): raise ValueError('OUT_OF_DOMAIN_BACKGROUND_FLUX')
        r=transfer((1,0,0,0),p.layers,nu_obs)
        delay=scalar(p.geometric_delay_s,'geometry_delay',0)+r['excess_delay_observer_s']
        mu=scalar(p.flux_magnification,'flux_magnification',0)
        flux=mu*r['transmission']*pulse_relative(t,delay,duration,g_source)
        terms.append(flux); ledger.append(dict(delay_s=delay,flux=flux,mu=mu,**r))
    if not ledger: raise ValueError('TOKEN_VAZIO_PATHS')
    return dict(relative_flux=checked(math.fsum(terms),'flux'),paths=ledger,claim_allowed=False)


def lens_images(mass_kg,y,z_lens,plasma_peak_delay_s=0.0,sigma_theta_e=1.0):
    """Thin point mass + diverging Gaussian electron overdensity screen.
    x,y in Einstein angles. Group-delay peak supplied in observer seconds at band.
    A=peak/(t0*sigma²) <= 1 excludes extra radial caustics; y>0 excludes alignment.
    Phase stationary equation x-y-1/x+A*x*exp(-x²/(2s²))=0.
    Group arrival includes POSITIVE plasma delay (not stationary phase delay).
    Caller must establish geometric optics, thin screen, weak gravity and scale.
    """
    m=scalar(mass_kg,'mass',0,strict=True); y=scalar(y,'y',1e-5,100)
    z=scalar(z_lens,'z_lens',0); s=scalar(sigma_theta_e,'sigma',.01,100)
    t0=checked((1+z)*4*G*m/C**3,'lens_time'); peak=scalar(plasma_peak_delay_s,'peak_delay',0)
    a=scalar(peak/(t0*s*s),'plasma_strength',0,1)
    def e(x): return math.exp(-.5*(x/s)**2)
    def f(x): return x-y-1/x+a*x*e(x)
    def root(lo,hi):
        if not f(lo)<0<f(hi): raise ValueError('ROOT_NOT_BRACKETED')
        for _ in range(100):
            mid=(lo+hi)/2
            if f(mid)>0: hi=mid
            else: lo=mid
        x=(lo+hi)/2
        if abs(f(x))>1e-10*max(1,y): raise ValueError('ROOT_RESIDUAL')
        return x
    result=[]
    for x in (root(1e-12,y+2),root(-y-2,-1e-12)):
        radial=1+1/x**2+a*e(x)*(1-(x/s)**2)
        tangential=y/x
        mu=1/abs(radial*tangential)
        delay=t0*(.5*(x-y)**2-math.log(abs(x)))+peak*e(x)
        result.append(dict(x=x,mu=mu,delay_s=delay,residual=f(x),parity=1 if radial*tangential>0 else -1))
    tmin=min(r['delay_s'] for r in result)
    return [dict(r,raw_arrival_s=r['delay_s'],delay_s=r['delay_s']-tmin) for r in result]


def spherical_ray(mass_kg, r_turn_m, fp_turn_hz, nu_infty_hz, power=2, steps=2048):
    """Schwarzschild + prescribed cold unmagnetized plasma fp²∝r^-power, r_turn>3GM/c².
    Scattering ray from/to infinity, no backreaction, no Kerr, no absorption.
    Hamiltonian radial discriminant: 1-A(r)(b²/r²+fp²/nu_inf²).
    Endpoint regularized by u=r_turn/r=1-t². Composite Simpson.
    """
    m=scalar(mass_kg,'mass',0); r=scalar(r_turn_m,'r_turn',0,strict=True)
    a=scalar(2*G*m/(C*C*r),'compactness',0,.65)
    p=scalar(power,'power',2,8); f=scalar(fp_turn_hz,'fp',0)/scalar(nu_infty_hz,'nu_inf',0,strict=True)
    X=scalar(f*f,'plasma_ratio_squared',0,.25)
    if not isinstance(steps,int) or isinstance(steps,bool) or steps<32 or steps>65536 or steps%2: raise ValueError('INVALID_STEPS')
    B=1/(1-a)-X; b=math.sqrt(B); slope=(1-a)*(2*B+p*X)-a*(B+X)
    if slope<=0: raise ValueError('OUT_OF_DOMAIN_TURNING_POINT')
    def integrand(t):
        if t==0:return 2*b/math.sqrt(slope)
        u=1-t*t
        up=u**p
        oneup=1 if u==0 else -math.expm1(p*math.log1p(-t*t))
        # factor t² analytically for first part; stable at turning point
        D=(1-a)*(B*t*t*(1+u)+X*oneup)-a*t*t*(B*u*u+X*up)
        if D<=0: raise ValueError('OUT_OF_DOMAIN_RADIAL_DISCRIMINANT')
        return 2*t*b/math.sqrt(D)
    h=1/steps
    integral=h/3*math.fsum((1 if i in (0,steps) else 4 if i%2 else 2)*integrand(i*h) for i in range(steps+1))
    return dict(deflection_rad=checked(2*integral-math.pi,'deflection'),impact_m=b*r,steps=steps,claim_allowed=False)


def parker_wind(n0,br0,t0,r0,r,v,omega,gamma=1.0,sin_colatitude=1.0):
    """Prescribed constant-speed wind outside reference radius; polytropic closure, no heliopause."""
    n0=scalar(n0,'n0',0); br0=scalar(br0,'br0'); t0=scalar(t0,'temperature0',0)
    r0=scalar(r0,'r0',0,strict=True); r=scalar(r,'r',r0); v=scalar(v,'v',0,.01*C,True)
    omega=scalar(omega,'rotation'); gamma=scalar(gamma,'gamma',1,5/3); s=scalar(sin_colatitude,'sin_colatitude',0,1)
    ratio=r0/r; n=n0*ratio**2; br=br0*ratio**2; bp=-br*omega*(r-r0)*s/v
    return dict(ne_m3=n,br_t=br,bphi_t=bp,temperature_k=t0*ratio**(2*(gamma-1)),magnetic_pressure_pa=(br*br+bp*bp)/(2*MU0))


def compression_vector(B, normal, los, ratio):
    """Ideal planar compression; B_normal invariant, transverse B amplified.
    Returns vector and LOS projection; only normal column conservation is guaranteed.
    """
    if not all(len(x)==3 for x in (B,normal,los)):raise ValueError('INVALID_VECTOR')
    B,n,l=([scalar(v,'vector') for v in x] for x in (B,normal,los)); k=scalar(ratio,'compression',0,strict=True)
    if not all(math.isclose(math.hypot(*x),1,abs_tol=1e-12) for x in (n,l)):raise ValueError('UNIT_VECTOR_REQUIRED')
    bn=math.fsum(x*y for x,y in zip(B,n)); out=tuple(k*(x-bn*y)+bn*y for x,y in zip(B,n))
    return dict(B_t=out,B_los_t=math.fsum(x*y for x,y in zip(out,l)),B_normal_t=bn)


def perpendicular_shock(rho,u,p,B,gamma=5/3):
    """Nonrelativistic ideal-MHD planar perpendicular fast shock; solve jump conditions.
    Mass, normal momentum, tangential flux freezing, total energy flux; no gravity
    inside infinitesimal shock; no collisionless heating partition or kinetics.
    """
    rho=scalar(rho,'rho',0,strict=True);u=scalar(u,'u',0,.01*C,True);p=scalar(p,'p',0,strict=True);B=scalar(B,'B');g=scalar(gamma,'gamma',1,2,True)
    m=B*B/(2*MU0); ram=rho*u*u
    if u*u<=(g*p+2*m)/rho:raise ValueError('OUT_OF_DOMAIN_NOT_SUPERFAST')
    def downstream(k):
        p2=p+ram*(1-1/k)+m*(1-k*k)
        return rho*k,u/k,p2,B*k
    def flux(r,v,p,b): return v*(.5*r*v*v+g*p/(g-1)+b*b/MU0)
    energy=flux(rho,u,p,B)
    # Factor trivial root k=1 from energy residual. Dimensionless quadratic.
    # a*k²+b*k+c=0 from Rankine-Hugoniot after cancelling k-1.
    A=m*(2-g); Q=(g-1)*ram/2+g*p+g*m; R=-(g+1)*ram/2
    # stable positive root including hydrodynamic A=0 limit
    k=-2*R/(Q+math.sqrt(Q*Q-4*A*R))
    r2,u2,p2,b2=downstream(k)
    if not k>1 or p2<=0 or p2/p<k**g:raise ValueError('NONPHYSICAL_SHOCK')
    residuals=dict(mass=(r2*u2)/(rho*u)-1,momentum=(r2*u2*u2+p2+b2*b2/(2*MU0))/(ram+p+m)-1,
                   magnetic_flux=0 if B==0 else b2*u2/(B*u)-1,energy=flux(r2,u2,p2,b2)/energy-1)
    if max(map(abs,residuals.values()))>1e-10:raise ValueError('CONSERVATION_RESIDUAL')
    return dict(compression=k,rho2=r2,u2=u2,p2=p2,B2=b2,residuals=residuals,claim_allowed=False)


def charge_exchange_survival(n_h,sigma,length):
    """Survival probability of original charge state in prescribed neutral column.
    Charge exchange is not destruction of hydrogen nuclei or photon extinction."""
    tau=checked(scalar(n_h,'neutral_H',0)*scalar(sigma,'sigma_CX',0)*scalar(length,'length',0),'CX_tau')
    return math.exp(-tau)


def opacity_mu(tau):
    return 2.5/math.log(10)*scalar(tau,'optical_depth',0)


def cholesky_chi2(residual,cov):
    """Small dense Gaussian quadratic form; reject non-SPD and asymmetric inputs.
    Not model evidence, not a fit. No inverse or silent jitter."""
    n=len(residual)
    if n<1 or len(cov)!=n or any(len(row)!=n for row in cov):raise ValueError('INVALID_COVARIANCE_SHAPE')
    r=[scalar(x,'residual') for x in residual]; a=[[scalar(x,'covariance') for x in row] for row in cov]
    L=[[0.0]*n for _ in range(n)]; y=[0.0]*n
    for i in range(n):
        for j in range(i+1):
            if a[i][j]!=a[j][i]:raise ValueError('ASYMMETRIC_COVARIANCE')
            d=a[i][j]-math.fsum(L[i][k]*L[j][k] for k in range(j))
            if i==j:
                if d<=0:raise ValueError('NON_SPD_COVARIANCE')
                L[i][j]=math.sqrt(d)
            else:L[i][j]=d/L[j][j]
        y[i]=(r[i]-math.fsum(L[i][k]*y[k] for k in range(i)))/L[i][i]
    return checked(math.fsum(v*v for v in y),'chi2')


def lensed_screen_pulse(t,duration,g_source,nu_obs,mass,y,z_lens,peak_layer,sigma_theta_e,foreground=()):
    """Point lens + Gaussian electron screen + foreground, using one common vacuum epoch.
    Screen dispersion enters group arrival exactly once (leading high-frequency term).
    Foreground is separate prescribed path, independent of image position.
    Screen H and B remain prescribed, not inferred from electron profile.
    """
    if peak_layer.j_i_per_m!=0 or any(l.j_i_per_m!=0 for l in foreground):
        raise ValueError('OUT_OF_DOMAIN_BACKGROUND_FLUX')
    z=scalar(z_lens,'lens_z',0);g=1/(1+z)
    if not math.isclose(g,peak_layer.g_to_observer,rel_tol=1e-12):raise ValueError('LENS_FRAME_MISMATCH')
    peak_layer.metrics(nu_obs)
    ratio=(plasma_frequency_hz(peak_layer.slab.ne_m3)/(nu_obs/g))**2
    if ratio>1e-4:raise ValueError('OUT_OF_DOMAIN_LEADING_SCREEN_DISPERSION')
    peak=peak_layer.slab.length_m/C*ratio/(2*g)
    images=lens_images(mass,y,z,peak,sigma_theta_e)
    ref=min(a['raw_arrival_s'] for a in lens_images(mass,y,z))
    out=[]
    for im in images:
        fac=math.exp(-.5*(im['x']/sigma_theta_e)**2)
        local=replace(peak_layer,slab=replace(peak_layer.slab,ne_m3=peak_layer.slab.ne_m3*fac,
              ion_mass_density_kg_m3=peak_layer.slab.ion_mass_density_kg_m3*fac))
        scr=transfer((1,0,0,0),(local,),nu_obs)
        r=transfer((1,0,0,0),(local,*foreground),nu_obs)
        fg=transfer((1,0,0,0),foreground,nu_obs)
        # Subtracting huge epochs is avoided by using only lens relative potentials.
        delay=im['raw_arrival_s']-ref+fg['excess_delay_observer_s']
        if delay<0 and abs(delay)<1e-12*max(1,abs(ref)):delay=0
        leading=peak*fac
        flux=im['mu']*r['transmission']*pulse_relative(t,delay,duration,g_source)
        out.append(dict(image=im,delay_s=delay,flux=flux,transmission=r['transmission'],
                        screen_leading_delay_s=leading,screen_exact_delay_s=scr['excess_delay_observer_s'],
                        foreground_delay_s=fg['excess_delay_observer_s'],
                        faraday_rad=r['faraday_rad'],dm_effective_pc_cm3=r['dm_effective_pc_cm3']))
    return dict(relative_flux=math.fsum(r['flux'] for r in out),images=out,claim_allowed=False)


def dispersion_faraday_bounds(length_m,ne_bounds,b_bounds,g,nu_obs):
    """Deterministic box bounds, no confidence-level claim; assumes constant slab.
    Allows signed B including crossing zero; correlation is NOT modeled.
    """
    L=scalar(length_m,'length',0);g=scalar(g,'g',0,strict=True);nu=scalar(nu_obs,'nu',0,strict=True)
    if len(ne_bounds)!=2 or len(b_bounds)!=2:raise ValueError('INVALID_INTERVAL')
    lo,hi=[scalar(x,'ne',0) for x in ne_bounds];bl,bh=[scalar(x,'B') for x in b_bounds]
    if lo>hi or bl>bh:raise ValueError('INVALID_INTERVAL_ORDER')
    vals=[]
    for n in (lo,hi):
        for b in (bl,bh):
            s=Slab(L,n,b,abs(b),0,0,0,0,0,0)
            vals.append(transfer((1,0,0,0),(Layer(s,g,nu/g),),nu))
    keys=('dm_effective_pc_cm3','rm_effective_rad_m2','excess_delay_observer_s','faraday_rad')
    return dict(bounds={k:[min(a[k] for a in vals),max(a[k] for a in vals)] for k in keys},
                uncertainty_kind='DETERMINISTIC_BOX_NOT_CONFIDENCE_INTERVAL',claim_allowed=False)


def detector_response(fluxes,response):
    """Nonnegative calibrated linear bin response, not absolute throughput inference."""
    xs=[scalar(x,'flux',0) for x in fluxes]
    if not xs or not response or any(len(r)!=len(xs) for r in response):raise ValueError('INVALID_RESPONSE_SHAPE')
    return [checked(math.fsum(scalar(a,'response',0)*x for a,x in zip(r,xs)),'detector') for r in response]
