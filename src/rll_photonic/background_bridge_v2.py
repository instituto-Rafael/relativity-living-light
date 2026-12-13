"""Flat background diagnostic bridge; NOT likelihood fit or perturbation closure.
Models share H0, Om, Or, optional fixed external r_d. RLL is phenomenological.
"""
from dataclasses import dataclass
import math
from .causal_chain_v2 import scalar, checked, opacity_mu, cholesky_chi2
C_KM=299792.458
MPC_KM=3.085677581491367e19
GYR_S=365.25*86400*1e9

@dataclass(frozen=True)
class Background:
    model: str
    H0: float
    Om: float
    Or: float
    w0: float|None=None
    wa: float|None=None
    Os: float|None=None
    zt: float|None=None
    wt: float|None=None
    def validate(self):
        scalar(self.H0,'H0',0,strict=True);scalar(self.Om,'Om',0,1);scalar(self.Or,'Or',0,1)
        if self.Om+self.Or>1:raise ValueError('FLAT_DENSITY_BUDGET')
        if self.model not in ('LCDM','wCDM','CPL','RLL'):raise ValueError('UNKNOWN_MODEL')
        expected={'LCDM':(), 'wCDM':('w0',),'CPL':('w0','wa'),'RLL':('Os','zt','wt')}[self.model]
        for key in ('w0','wa','Os','zt','wt'):
            value=getattr(self,key)
            if key not in expected and value is not None:raise ValueError('UNUSED_PARAMETER:'+key)
            if key in expected: scalar(value,key)
        if self.model=='RLL':
            scalar(self.Os,'Os',0,1-self.Om-self.Or);scalar(self.wt,'wt',0,strict=True);scalar(self.zt,'zt',0)


def rll_sector(z,zt,wt):
    z=scalar(z,'z',0,20);zt=scalar(zt,'zt',0);wt=scalar(wt,'wt',0,strict=True)
    x=(z-zt)/wt; e=math.exp(-abs(x)); f=e/(1+e) if x>=0 else 1/(1+e)
    q=(1+z)**3; df=(1+z)*e/(1+e)**2/wt
    density=f+(1-f)*q; deriv=df*(1-q)-3*(1-f)*q
    p_cons=-density-deriv/3
    return dict(g=density,dg_dln_a=deriv,p_original=-f,p_conserved=p_cons,
                continuity_original=deriv+3*(density-f),continuity_conserved=deriv+3*(density+p_cons))


def H(b,z):
    b.validate();z=scalar(z,'z',0,20);a=1+z;de=1-b.Om-b.Or
    if b.model=='LCDM': d=de
    elif b.model=='wCDM':d=de*a**(3*(1+b.w0))
    elif b.model=='CPL':d=de*math.exp(3*(1+b.w0+b.wa)*math.log(a)-3*b.wa*z/a)
    else:d=de-b.Os+b.Os*rll_sector(z,b.zt,b.wt)['g']
    return checked(b.H0*math.sqrt(b.Om*a**3+b.Or*a**4+d),'H')


def observables(b,z,rd_mpc,tau,steps=2048):
    """Flat FLRW distances, opacity changes only apparent SN magnitude.
    No BAO covariance or sound-horizon prediction; rd must be explicitly supplied.
    """
    z=scalar(z,'z',0,20);rd=scalar(rd_mpc,'external_rd_mpc',0,strict=True);tau=scalar(tau,'tau',0)
    if not isinstance(steps,int) or isinstance(steps,bool) or steps<32 or steps>65536 or steps%2:raise ValueError('INVALID_STEPS')
    h=z/steps; pairs=[]
    for i in range(steps+1):
        x=i*h;w=1 if i in (0,steps) else 4 if i%2 else 2;inv=1/H(b,x);pairs.append((w*inv,w*inv/(1+x)))
    dm=C_KM*h/3*math.fsum(a for a,_ in pairs);tl=MPC_KM/GYR_S*h/3*math.fsum(v for _,v in pairs)
    dh=C_KM/H(b,z);da=dm/(1+z);dl=dm*(1+z);dmu=opacity_mu(tau)
    mu=None if dl==0 else 5*math.log10(dl)+25+dmu
    return dict(H_km_s_Mpc=H(b,z),lookback_Gyr=tl,DM_Mpc=dm,DA_Mpc=da,DL_Mpc=dl,DH_over_rd=dh/rd,DM_over_rd=dm/rd,
                DV_over_rd=(z*dm*dm*dh)**(1/3)/rd,mu_apparent=mu,delta_mu=dmu,eta_apparent=math.exp(tau/2),claim_allowed=False)
