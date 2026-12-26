#!/usr/bin/env python3
"""Feasibility-Aware Antenna Tool v1
Physics checks + RBF surrogate (trained on HFSS cavity batch) + uncertainty
+ verdict + smallest-fix search + HFSS prompt generation.
Data: 15 HFSS solves, depth 5-15mm x slot 68/72/77mm, matched BW.
"""
import csv, math, argparse, json, os
DATA=os.path.join(os.path.dirname(os.path.abspath(__file__)), 'slot_cavity_batch_results.csv')
rows=list(csv.DictReader(open(DATA)))
X=[(float(r['depth_mm']),float(r['slot_mm'])) for r in rows]
Y=[float(r['matched_BW_MHz']) for r in rows]
R=[float(r['R_245']) for r in rows]
def scale(p): return (p[0]/5.0,p[1]/10.0)
def kernel(a,b,l=1.2):
    a,b=scale(a),scale(b); return math.exp(-((a[0]-b[0])**2+(a[1]-b[1])**2)/(2*l*l))
# kernel ridge solve (pure python Gaussian elimination)
n=len(X); K=[[kernel(X[i],X[j])+(0.05 if i==j else 0) for j in range(n)] for i in range(n)]
def solve(A,b):
    n=len(b); M=[row[:]+[b[i]] for i,row in enumerate(A)]
    for c in range(n):
        piv=max(range(c,n),key=lambda r:abs(M[r][c])); M[c],M[piv]=M[piv],M[c]
        for r in range(n):
            if r!=c:
                f=M[r][c]/M[c][c]
                for k in range(c,n+1): M[r][k]-=f*M[c][k]
    return [M[i][n]/M[i][i] for i in range(n)]
alpha=solve(K,Y)
def predict(depth,slot):
    ks=[kernel((depth,slot),x) for x in X]
    bw=sum(a*k for a,k in zip(alpha,ks))
    nearest=min(math.hypot((depth-d)/2.5,(slot-s)/5) for d,s in X)
    unc=min(0.6,0.15+0.25*nearest)  # grows away from HFSS data
    return max(bw,0),unc,nearest
def physics(depth,slot,freq=2.45,need_bw=83.5):
    fails=[]
    lam=299.792458/freq  # mm
    if slot<0.42*lam: fails.append(f'slot {slot}mm < ~half-wave {lam/2:.0f}mm (cavity needs longer)')
    if depth<6.5: fails.append('cavity depth <6.5mm: HFSS depth5 BW 68-92MHz, R<6ohm, matching fails')
    # Chu: sphere radius from clear space approx slot x depth
    a=math.hypot(slot,depth)/2; kr=2*math.pi*a/lam; qmin=1/kr**3+1/kr
    fbw=need_bw/(freq*1000)
    if fbw>1/qmin: fails.append(f'Chu limit: max FBW {1/qmin:.1%} < needed {fbw:.1%}')
    return fails,{'lambda_mm':round(lam,1),'kr':round(kr,2),'Qmin':round(qmin,2)}
def verdict(depth,slot,need_bw=83.5):
    fails,phys=physics(depth,slot,need_bw=need_bw)
    bw,unc,near=predict(depth,slot)
    if fails: v='INFEASIBLE'
    elif bw*(1-unc)>=need_bw: v='FEASIBLE'
    elif bw*(1+unc)<need_bw: v='INFEASIBLE'
    else: v='UNCERTAIN'
    fix=None
    if v!='FEASIBLE':
        best=None
        for d in [x/2 for x in range(10,41)]:
            for s in range(60,91,2):
                if physics(d,s,need_bw=need_bw)[0]: continue
                b,u,_=predict(d,s)
                if b*(1-u)>=need_bw:
                    cost=abs(d-depth)*2+abs(s-slot)
                    if best is None or cost<best[0]: best=(cost,d,s,b)
        if best: fix=f'smallest change: depth {best[1]}mm, slot {best[2]}mm (pred BW {best[3]:.0f}MHz)'
    prompt=(f'HFSS PyAEDT: metal plate 160x80x1mm, straight slot {slot}x3mm, '
            f'cavity 90x40x{depth}mm behind, direct port 5mm from closed end, '
            f'setup 2.45GHz, sweep 1.8-3.4GHz, export S11 and Z at 2.45GHz.')
    if v=='FEASIBLE': stmt=f'YES, this design should work. Depth {depth}mm and slot {slot}mm should cover the full Bluetooth band with simple matching. No HFSS run needed first.'
    elif v=='INFEASIBLE': stmt=f'NO, this design will not work as given. Reason: {fails[0] if fails else "predicted bandwidth too small"}. '+(fix or '')
    else: stmt=f'MAYBE. Depth {depth}mm and slot {slot}mm are borderline, prediction is too uncertain. Run one HFSS simulation to decide.'
    return {'statement':stmt,'verdict':v,'depth_mm':depth,'slot_mm':slot,'pred_matched_BW_MHz':round(bw),
            'uncertainty':f'{unc:.0%}','need_BW_MHz':need_bw,'physics_fails':fails,
            'physics':phys,'smallest_fix':fix,'hfss_prompt':prompt if v=='UNCERTAIN' else None}
if __name__=='__main__':
    ap=argparse.ArgumentParser(); ap.add_argument('depth',type=float); ap.add_argument('slot',type=float)
    ap.add_argument('--need',type=float,default=83.5); a=ap.parse_args()
    print(json.dumps(verdict(a.depth,a.slot,a.need),indent=2))

def spec_check(max_depth, max_slot, need_bw=83.5, min_eff=None):
    """Engineer spec: available depth/slot space, needed BW.
    Searches inside the allowed space for any feasible design."""
    best=None
    d=5.0
    while d<=max_depth+1e-9:
        s=60
        while s<=max_slot:
            r=verdict(round(d,1),s,need_bw)
            if r['verdict']=='FEASIBLE':
                score=r['pred_matched_BW_MHz']
                if best is None or score>best[0]: best=(score,round(d,1),s,r)
            s+=2
        d+=0.5
    if best:
        return {'statement':f"YES, feasible inside your spec (depth <={max_depth}mm, slot <={max_slot}mm). "
                f"Use depth {best[1]}mm, slot {best[2]}mm. It should cover {need_bw}MHz band.",
                'verdict':'FEASIBLE','design':best[3]}
    r=verdict(max_depth,max_slot,need_bw)
    return {'statement':f"NO, not feasible inside your spec (depth <={max_depth}mm, slot <={max_slot}mm). "
            f"{r['smallest_fix'] or 'Increase depth or slot space.'}",
            'verdict':'INFEASIBLE','closest':r}
