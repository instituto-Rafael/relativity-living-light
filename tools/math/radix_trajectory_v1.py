"""RLL formal shadow: exact generating paths, not a physical model."""
import argparse
import hashlib
import json
from fractions import Fraction
from math import lcm
from pathlib import Path


def generate(p, q, bases):
    """Euclidean states retain raw input, integer prefix, radix and residual."""
    bases = tuple(bases)
    if type(p) is not int or type(q) is not int or q <= 0:
        raise ValueError('integer numerator and positive denominator required')
    if len(bases) > 128 or any(type(b) is not int or not 2 <= b <= 1000000 for b in bases):
        raise ValueError('radix outside bounded domain')
    a, r = divmod(p, q)
    states = [dict(i=0, B=1, A=a, r=r, b=None, d=None)]
    B = 1
    for i, b in enumerate(bases, 1):
        d, r = divmod(b*r, q)
        B *= b
        a = b*a + d
        states.append(dict(i=i, B=B, A=a, r=r, b=b, d=d))
    return dict(p=p, q=q, states=states)


def verify(trace):
    """Independent prefix formula plus inverse-edge checks; fail closed."""
    if not isinstance(trace, dict) or not {'p', 'q', 'states'} <= trace.keys():
        return False
    p, q, states = trace['p'], trace['q'], trace['states']
    if (type(p) is not int or type(q) is not int or q <= 0
            or not isinstance(states, list) or not 1 <= len(states) <= 129):
        return False
    B = 1
    for i, s in enumerate(states):
        if not isinstance(s, dict) or not {'i', 'B', 'A', 'r', 'b', 'd'} <= s.keys():
            return False
        if any(type(s[k]) is not int for k in ('i', 'B', 'A', 'r')):
            return False
        if i == 0:
            if s['b'] is not None or s['d'] is not None:
                return False
        else:
            b, d = s['b'], s['d']
            if type(b) is not int or type(d) is not int or not 2 <= b <= 1000000 or not 0 <= d < b:
                return False
            B *= b
            prev = states[i-1]
            if (s['A']-d, s['r']+q*d) != (b*prev['A'], b*prev['r']):
                return False
        if s['i'] != i or s['B'] != B or not 0 <= s['r'] < q:
            return False
        if (s['A'], s['r']) != divmod(p*B, q):
            return False
    return True


def scale_graph(pairs):
    """Local additive integer scale; retain ordered original operands."""
    pairs = tuple(pairs)
    if not pairs or any(type(p) is not int or type(q) is not int or q <= 0 for p, q in pairs):
        raise ValueError('nonempty rational graph required')
    D = lcm(*(Fraction(p, q).denominator for p, q in pairs))
    X = [int(Fraction(p, q)*D) for p, q in pairs]
    return dict(scale=D, operands=[list(pair) for pair in pairs], integers=X,
                prefixes=[0]+[sum(X[:i]) for i in range(1, len(X)+1)])


def rotate(u, v):
    return -v, u+v


def unrotate(u, v):
    return u+v, -u


def geometry(trace):
    """Declared embedding: digit counts as 60-degree steps, not intrinsic metric."""
    if not verify(trace):
        raise ValueError('invalid generating trace')
    u, v, total = 1, 0, 0
    rows = []
    for s in trace['states']:
        d = s['d'] or 0
        total += d
        for _ in range(d % 6):
            u, v = rotate(u, v)
        turns, phase = divmod(total, 6)
        rows.append(dict(i=s['i'], u=u, v=v, turns=turns, phase=phase,
                         radius_numerator=1, radius_denominator=s['B']))
    return rows


def report():
    cases = {str(b): generate(1, 3, [b]*10) for b in (3, 10, 30, 31)}
    cases['mixed'] = generate(1, 3, [3, 4, 6, 9, 14, 22, 35])
    if not all(verify(t) for t in cases.values()):
        raise RuntimeError('generating invariant failed')
    return dict(schema='rll.radix_trajectory.v1', claim_allowed=False,
                publication_effect='NONE', physical_model='NOT_TESTED',
                traces=cases, geometry={k: geometry(t) for k, t in cases.items()},
                additive_graph=scale_graph([(1, 3)]*10))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out-dir', type=Path, required=True)
    out = parser.parse_args().out_dir
    out.mkdir(parents=True, exist_ok=True)
    raw = (json.dumps(report(), sort_keys=True, indent=2)+'\n').encode()
    (out/'report.json').write_bytes(raw)
    receipt = dict(scope='formal finite synthetic math only', claim_allowed=False,
                   source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                   report_sha256=hashlib.sha256(raw).hexdigest())
    (out/'receipt.json').write_text(json.dumps(receipt, sort_keys=True, indent=2)+'\n')


if __name__ == '__main__':
    main()
