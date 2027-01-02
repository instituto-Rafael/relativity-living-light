"""Independent economic research operators; no cosmological imports."""
import math
import statistics

def finite(*xs):
    if not all(math.isfinite(x) for x in xs):
        raise ValueError("nonfinite input")

def fx_return(asset, currency):
    finite(asset,currency)
    if asset < -1 or currency <= -1:
        raise ValueError("invalid gross return")
    return (1+asset)*(1+currency)-1

def real_return(nominal,inflation):
    finite(nominal,inflation)
    if nominal < -1 or inflation <= -1:
        raise ValueError("invalid gross return")
    return (1+nominal)/(1+inflation)-1

def roi(gain,capital):
    finite(gain,capital)
    if capital <= 0: raise ValueError("capital must be positive")
    return gain/capital

def npv(rate,flows):
    finite(rate,*flows)
    if rate <= -1: raise ValueError("discount rate")
    return math.fsum(v/(1+rate)**i for i,v in enumerate(flows))

def payback(capital,flows):
    finite(capital,*flows)
    if capital <= 0: raise ValueError("capital")
    total=0
    for i,v in enumerate(flows):
        if total+v >= capital:
            return i+(capital-total)/v
        total+=v
    return None

def bullwhip(orders,demand):
    finite(*orders,*demand)
    if len(orders)!=len(demand) or len(demand)<2: raise ValueError("aligned series required")
    den=statistics.variance(demand)
    return statistics.variance(orders)/den if den else None

def reconcile(opening, inflows, outflows, closing):
    finite(opening,*inflows,*outflows,closing)
    return closing-math.fsum([opening,*inflows,*(-x for x in outflows)])

def toroidal_distance(a,b):
    if len(a)!=len(b) or not a: raise ValueError("dimension mismatch")
    finite(*a,*b)
    return math.sqrt(math.fsum(min((x-y)%1,(y-x)%1)**2 for x,y in zip(a,b)))

def coherence(c,h):
    finite(c,h)
    if not (0<=c<=1 and 0<=h<=1): raise ValueError("normalized input required")
    return (1-h)*c
