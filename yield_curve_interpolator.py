"""Interpolate discount factors or zero rates with explicit extrapolation and validation."""
import argparse
import json
import sys
from pathlib import Path
import math


def number(value, name):
    if isinstance(value, bool) or not isinstance(value, (int, float, str)):
        raise ValueError(f"{name} must be numeric")
    try:
        result = float(value)
    except (ValueError, OverflowError):
        raise ValueError(f"{name} must be numeric") from None
    if not math.isfinite(result):
        raise ValueError(f"{name} must be finite")
    return result

def run(data):
    raw=data['nodes']
    if not isinstance(raw,list) or len(raw)<2: raise ValueError('at least two nodes required')
    nodes=[]
    for p in raw:
        t=number(p['years'],'years'); df=number(p['discount_factor'],'discount_factor')
        if t<=0 or df<=0: raise ValueError('maturities and discount factors must be positive')
        nodes.append((t,df))
    if any(b[0]<=a[0] for a,b in zip(nodes,nodes[1:])): raise ValueError('nodes must be strictly time-increasing')
    method=data.get('method','log-discount')
    if method not in ('log-discount','linear-zero'): raise ValueError('unsupported interpolation')
    extrap=data.get('allow_extrapolation',False)
    if not isinstance(extrap,bool): raise ValueError('allow_extrapolation must be Boolean')
    out=[]
    for q in data['query_years']:
        t=number(q,'query_years')
        outside=t<nodes[0][0] or t>nodes[-1][0]
        if t<=0 or (outside and not extrap): raise ValueError('query outside curve domain')
        # select neighboring segment; use edges only on explicit extrapolation
        i=next((j for j in range(len(nodes)-1) if t<=nodes[j+1][0]),len(nodes)-2)
        (a,da),(b,db)=nodes[i:i+2]
        w=(t-a)/(b-a)
        if method=='log-discount': logdf=(1-w)*math.log(da)+w*math.log(db)
        else:
            z=(1-w)*(-math.log(da)/a)+w*(-math.log(db)/b)
            logdf=-t*z
        df=math.exp(logdf)
        if df<=0 or not math.isfinite(df): raise ValueError('discount factor outside numeric range')
        out.append(dict(years=t,discount_factor=df,continuous_zero_rate=-logdf/t,extrapolated=outside))
    return dict(method=method,points=out)

def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input', help='JSON file, or - for stdin')
    args = parser.parse_args(argv)
    try:
        raw = sys.stdin.read() if args.input == '-' else Path(args.input).read_text(encoding='utf-8')
        data = json.loads(raw)
        if not isinstance(data, dict):
            raise ValueError('input must be a JSON object')
        print(json.dumps(run(data), indent=2, allow_nan=False))
    except (ValueError, TypeError, KeyError, ArithmeticError, OSError) as error:
        print(f'error: {error}', file=sys.stderr)
        return 2
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
