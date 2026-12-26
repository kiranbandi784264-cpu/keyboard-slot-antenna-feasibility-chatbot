import csv, math
rows=list(csv.DictReader(open('/home/hatch/workspace/proactivity/hfss-slot-noon-20261226/slot_cavity_batch_results.csv')))
data=[(float(r['depth_mm']),float(r['slot_mm']),float(r['matched_BW_MHz']),float(r['R_245'])) for r in rows]
def predict(depth,slot):
    # inverse-distance weighted from HFSS batch (v0 surrogate)
    num=den=0; nearest=1e9
    for d,s,bw,r in data:
        dist=math.hypot((depth-d)/2.5,(slot-s)/5)
        nearest=min(nearest,dist); w=1/(dist*dist+0.05)
        num+=w*bw; den+=w
    return num/den, nearest
def verdict(depth,slot,need_bw=83.5):
    # physics checks
    if slot<55: return 'INFEASIBLE','slot too short for 2.45GHz half-wave (~61mm in air, longer in cavity)'
    if depth<6.5: return 'INFEASIBLE','cavity too shallow, HFSS batch depth5 BW only 68-92MHz, R<6ohm'
    bw,near=predict(depth,slot)
    unc=0.35 if near>1 else 0.2
    if bw*(1-unc)>=need_bw: v='FEASIBLE'
    elif bw*(1+unc)<need_bw: v='INFEASIBLE'
    else: v='UNCERTAIN - run HFSS'
    return v,f'predicted matched BW ~{bw:.0f}MHz (need {need_bw}), uncertainty {unc:.0%}, nearest HFSS point dist {near:.2f}'
if __name__=='__main__':
    import sys
    d,s=float(sys.argv[1]),float(sys.argv[2])
    print(verdict(d,s))
