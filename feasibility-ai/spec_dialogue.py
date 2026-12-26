"""Ask -> confirm -> verdict. Engineer gives vague spec, tool asks missing
attributes, confirms summary, only then gives feasible/infeasible statement."""
from feasibility_tool import spec_check
QUESTIONS=[
 ('freq_ghz','Which frequency band? (GHz, e.g. 2.45)'),
 ('need_bw','How much bandwidth needed? (MHz)'),
 ('max_depth','Max cavity depth / thickness available? (mm)'),
 ('max_slot','Max slot / antenna length available? (mm)'),
 ('min_eff','Minimum efficiency needed? (%, or skip)'),
 ('s11_db','S11 limit? (dB, e.g. -10, or skip)'),
]
def next_question(spec):
    for k,q in QUESTIONS:
        if k not in spec: return q
    return None
def confirm_text(spec):
    return (f"Confirm spec: freq {spec['freq_ghz']}GHz, BW {spec['need_bw']}MHz, "
            f"depth <={spec['max_depth']}mm, slot <={spec['max_slot']}mm, "
            f"efficiency >={spec.get('min_eff','-')}%, S11 <={spec.get('s11_db','-')}dB. Correct?")
def final(spec, confirmed=True):
    if not confirmed: return 'Not confirmed, no verdict yet.'
    return spec_check(spec['max_depth'],spec['max_slot'],need_bw=spec['need_bw'])['statement']
if __name__=='__main__':
    spec={}
    print('Engineer: I want small antenna, high bandwidth')
    while (q:=next_question(spec)): print('Tool asks:',q); break
    spec={'freq_ghz':2.45,'need_bw':83.5,'max_depth':10,'max_slot':80,'min_eff':40,'s11_db':-10}
    print(confirm_text(spec)); print(final(spec,True))
