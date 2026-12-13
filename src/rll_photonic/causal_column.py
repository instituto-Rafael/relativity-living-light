"""Bounded RLL-PCL diagnostic transport; SI inputs; no cosmological fit.
Cold weakly magnetized local slabs, fixed prescribed geometry, no GRMHD.
None means unknown, never silently zero. All model outputs are synthetic.
"""
from dataclasses import dataclass
from math import exp, expm1, sqrt, log, log1p, pi, isfinite, cos, sin, hypot

C=299792458.0
E=1.602176634e-19
ME=9.1093837139e-31
MP=1.67262192595e-27
EPS0=8.8541878128e-12
MU0=1.25663706212e-6
KB=1.380649e-23
G=6.67430e-11
PC=3.085677581491367e16
AU=149597870700.0


def finite(x):
    if x is None or not isfinite(x):
        raise ValueError('TOKEN_VAZIO_OR_NONFINITE')
    return x


def nonneg(x):
    if finite(x)<0: raise ValueError('negative input')
    return x


def positive(x):
    if finite(x)<=0: raise ValueError('nonpositive input')
    return x


@dataclass(frozen=True)
class Slab:
    length_m: float
    ne_m3: float
    b_parallel_t: float
    b_total_t: float
    neutral_h_m3: float
    sigma_h_m2: float  # effective cross section at specified local frequency
    alpha_other_m_inv: float
    temperature_e_k: float
    ion_mass_density_kg_m3: float
    wind_speed_m_s: float

    def validate(self):
        for x in (self.length_m,self.ne_m3,self.b_total_t,self.neutral_h_m3,
                  self.sigma_h_m2,self.alpha_other_m_inv,self.temperature_e_k,
                  self.ion_mass_density_kg_m3,self.wind_speed_m_s): nonneg(x)
        if abs(finite(self.b_parallel_t))>self.b_total_t: raise ValueError('B projection exceeds magnitude')
        if self.wind_speed_m_s>=C: raise ValueError('wind outside domain')
        if KB*self.temperature_e_k/(ME*C*C)>.01: raise ValueError('relativistic electrons outside slab model')


def plasma_frequency_hz(ne_m3):
    return sqrt(nonneg(ne_m3)*E*E/(EPS0*ME))/(2*pi)


def slab_observables(s,nu_hz):
    s.validate(); positive(nu_hz)
    fp=plasma_frequency_hz(s.ne_m3); fc=E*s.b_total_t/(2*pi*ME)
    x=(fp/nu_hz)**2
    if x>.01 or fc/nu_hz>.01: raise ValueError('outside high frequency weak magnetization domain')
    # stable evaluation of 1/sqrt(1-x)-1; cold unmagnetized group delay
    root=sqrt(1-x)
    delay=s.length_m/C*x/(root*(1+root))
    dm=s.ne_m3*s.length_m/(1e6*PC)
    rm=0.812*dm*s.b_parallel_t/1e-10 # pc cm^-3, microgauss
    tau=(s.neutral_h_m3*s.sigma_h_m2+s.alpha_other_m_inv)*s.length_m
    ub=s.b_total_t**2/(2*MU0)
    return {'vacuum_s':s.length_m/C,'dispersion_s':delay,'dm_pc_cm3':dm,
            'rm_rad_m2':rm,'faraday_rad':rm*(C/nu_hz)**2,'tau':tau,
            'transmission':exp(-tau),'neutral_h_column_m2':s.neutral_h_m3*s.length_m,
            'electron_pressure_pa':s.ne_m3*KB*s.temperature_e_k,
            'magnetic_pressure_pa':ub,'magnetic_mass_equiv_kg_m3':ub/C**2,
            'ram_pressure_pa':s.ion_mass_density_kg_m3*s.wind_speed_m_s**2}


def propagate(stokes,slabs,nu_hz):
    """No in-scattering/emission, no Faraday conversion; fixed frequency and static slabs."""
    if len(stokes)!=4: raise ValueError('expected Stokes IQUV')
    i,q,u,v=map(finite,stokes)
    if i<0 or hypot(q,u,v)>i: raise ValueError('unphysical Stokes')
    metrics={k:0.0 for k in ('vacuum_s','dispersion_s','dm_pc_cm3','rm_rad_m2','faraday_rad','tau','neutral_h_column_m2')}
    for s in slabs:
        r=slab_observables(s,nu_hz)
        for k in metrics: metrics[k]+=r[k]
    a=exp(-metrics['tau']); theta=2*metrics['faraday_rad']
    out=(i*a,a*(q*cos(theta)-u*sin(theta)),a*(q*sin(theta)+u*cos(theta)),a*v)
    return {'stokes':out,'removed_I':i*(-expm1(-metrics['tau'])),'transmission':a,**metrics,
            'claim_allowed':False}


def point_lens(mass_kg,y,z_lens=0.0):
    """Geometric optics, weak-field thin point lens; y=beta/theta_E >0.
    Unresolved point-source flux magnifications, relative delays only.
    No absolute delay, no near-horizon ray tracing, no plasma lens solving.
    """
    positive(mass_kg); positive(y); nonneg(z_lens)
    root=hypot(y,2); a=(y*y+2)/(y*root)
    # asinh equivalent avoids cancellation for positive y
    from math import asinh
    dt=(1+z_lens)*4*G*mass_kg/C**3*(y*root/2+2*asinh(y/2))
    return ((0.0,(a+1)/2),(dt,(a-1)/2))


def received_top_hat(t_s,start_s,duration_s,base_delay_s,z_source,paths):
    """Relative integrated flux template, not specific intensity or absolute luminosity.
    paths=(relative delay s, nonnegative calibrated flux multiplier)."""
    finite(t_s); finite(start_s); positive(duration_s); nonneg(base_delay_s); nonneg(z_source)
    total=0.0
    for delay,weight in paths:
        nonneg(delay); nonneg(weight)
        start=start_s+base_delay_s+delay
        if start<=t_s<start+duration_s*(1+z_source): total+=weight
    return total


def wind_density(n_ref_m3,r_ref_m,r_m):
    """Steady spherical constant-speed flow, not heliopause model."""
    return nonneg(n_ref_m3)*(positive(r_ref_m)/positive(r_m))**2


def charge_exchange_rate_s(neutral_density_m3,sigma_m2,relative_speed_m_s):
    return nonneg(neutral_density_m3)*nonneg(sigma_m2)*nonneg(relative_speed_m_s)


def ambipolar_delta_v(ne_start_m3,ne_end_m3,te_k):
    """Isothermal electron pressure balance only, E=-grad(p_e)/(e*n_e).
    Delta potential V_end-V_start; not a measured Voyager voltage."""
    return KB*nonneg(te_k)/E*(log(positive(ne_end_m3))-log(positive(ne_start_m3)))


def photon_column(number_density_m3,length_m):
    return nonneg(number_density_m3)*nonneg(length_m)


def compressed_perpendicular(s,ratio):
    """Prescribed 1D compression normal to transverse B, fixed area.
    B_parallel is LOS projection, not compression-axis component. All B must
    be transverse to compression axis. Isothermal; neutral column conserved
    by assumed co-compression; no shock/energy or momentum evolution solved.
    """
    from dataclasses import replace
    s.validate(); positive(ratio)
    return replace(s,length_m=s.length_m/ratio,ne_m3=s.ne_m3*ratio,
                   b_parallel_t=s.b_parallel_t*ratio,b_total_t=s.b_total_t*ratio,
                   neutral_h_m3=s.neutral_h_m3*ratio,
                   ion_mass_density_kg_m3=s.ion_mass_density_kg_m3*ratio)


def schwarzschild_static_redshift(mass_kg,r_emit_m,r_observe_m):
    """Static observers outside Schwarzschild horizon, vacuum; not Kerr or ray tracing."""
    positive(mass_kg); positive(r_emit_m); positive(r_observe_m)
    rs=2*G*mass_kg/C**2
    if min(r_emit_m,r_observe_m)<=rs: raise ValueError('static observer not outside horizon')
    return sqrt((1-rs/r_emit_m)/(1-rs/r_observe_m))


def vacuum_spectral_shift(nu_emit_hz,stokes,g):
    """Corresponding frequency-bin specific intensity; parallel transported basis.
    Does not include image solid-angle magnification or plasma transfer.
    """
    positive(nu_emit_hz); positive(g)
    if len(stokes)!=4: raise ValueError('expected Stokes IQUV')
    i,q,u,v=map(finite,stokes)
    if i<0 or hypot(q,u,v)>i: raise ValueError('unphysical Stokes')
    return nu_emit_hz*g,tuple(g**3*x for x in stokes)
