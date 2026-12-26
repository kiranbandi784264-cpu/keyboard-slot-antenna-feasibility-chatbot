"""Environment batch: PCB / battery / hand / desk near best slot (77mm, depth10).
Cases: baseline, pcb2/5/10, battery5/10, hand0/5/10, desk, all.
Each ~40s, 11 solves. CSV out for feasibility tool training.
Run on PC: py -3.12 slot_environment_batch.py
"""
import csv, math, os, time
from ansys.aedt.core import Hfss
CASES=[('pcb8',{'pcb':8}),
 ('battery5',{'battery':5}),('battery6',{'battery':6}),
 ('hand0',{'hand':0}),('hand5',{'hand':5}),('hand10',{'hand':10}),
 ('desk',{'desk':1}),('all',{'pcb':5,'battery':6,'hand':5,'desk':1})]
TAG=time.strftime("%H%M%S"); rows=[]
for case,env in CASES:
    name=f"Env_{case}_{TAG}"; print(f"\n=== {case} {env} ===",flush=True)
    hfss=Hfss(student_version=True,project=r"C:\Users\Kiran\Documents\Ansoft\MetalSlot_Keyboard_2p45GHz.aedt",design=name,solution_type="Modal")
    hfss.modeler.model_units="mm"; length,depth=77.0,10.0; feed_x=-length/2+5
    plate=hfss.modeler.create_box([-80,-40,0],[160,80,1],name="MetalPlate",material="aluminum")
    slot=hfss.modeler.create_box([-length/2,-1.5,-0.5],[length,3,2],name="SlotCut",material="vacuum")
    hfss.modeler.subtract(blank_list=[plate],tool_list=[slot],keep_originals=False)
    for nm,pos,sz in [("CavityBack",[-45,-20,-depth-1],[90,40,1]),("CavityTop",[-45,20,-depth],[90,1,depth]),
      ("CavityBottom",[-45,-21,-depth],[90,1,depth]),("CavityRight",[45,-20,-depth],[1,40,depth]),
      ("CavityLeft",[-46,-20,-depth],[1,40,depth])]:
        o=hfss.modeler.create_box(pos,sz,name=nm,material="aluminum"); o.color=(0,0,255)
    if 'pcb' in env:  # FR4 board inside cavity, distance from plate
        o=hfss.modeler.create_box([-40,-18,-env['pcb']-1.6],[80,36,1.6],name="PCB",material="FR4_epoxy"); o.color=(0,180,0)
    if 'battery' in env:
        o=hfss.modeler.create_box([-30,-15,-env['battery']-4],[60,30,4],name="Battery",material="aluminum"); o.color=(255,165,0)
    if 'hand' in env:  # hand block in front of slot (+z), tissue-like
        hfss.materials.add_material("hand_tissue"); m=hfss.materials["hand_tissue"]
        m.permittivity=40; m.conductivity=1.0
        o=hfss.modeler.create_box([-40,-20,1+env['hand']],[80,40,15],name="Hand",material="hand_tissue"); o.color=(255,180,150)
    if 'desk' in env:
        o=hfss.modeler.create_box([-80,-40,-30],[160,80,10],name="Desk",material="FR4_epoxy"); o.color=(160,120,80)
    hfss.modeler.create_rectangle("YZ",[feed_x,-1.5,0],[3,1],name="PortSheet")
    hfss.lumped_port(assignment="PortSheet",name="Port1",impedance=50,integration_line=hfss.axis_directions.YPos)
    hfss.modeler.create_box([-110,-70,-60],[220,140,130],name="AirBox",material="vacuum")
    hfss.assign_radiation_boundary_to_objects("AirBox")
    setup=hfss.create_setup(name="Setup1",setup_type="HFSSDriven")
    setup.props["Frequency"]="2.45GHz"; setup.props["MaximumPasses"]=15; setup.props["MaxDeltaS"]=0.02; setup.update()
    hfss.create_linear_count_sweep(setup="Setup1",unit="GHz",start_frequency=1.8,stop_frequency=3.4,num_of_freq_points=401,name="Sweep",sweep_type="Interpolating")
    hfss.save_project(); hfss.analyze_setup("Setup1")
    data=hfss.post.get_solution_data(expressions="dB(S(Port1,Port1))",setup_sweep_name="Setup1 : Sweep")
    freq,vals=data.get_expression_data(expression="dB(S(Port1,Port1))",formula="real")
    freq=[float(f)/1e9 if float(f)>100 else float(f) for f in freq]; vals=[float(v) for v in vals]
    i=min(range(len(vals)),key=lambda k:vals[k])
    zdata=hfss.post.get_solution_data(expressions="Z(Port1,Port1)",setup_sweep_name="Setup1 : Sweep")
    zf,zr=zdata.get_expression_data(expression="Z(Port1,Port1)",formula="real")
    _,zi=zdata.get_expression_data(expression="Z(Port1,Port1)",formula="imag")
    zf=[float(f)/1e9 if float(f)>100 else float(f) for f in zf]
    k=min(range(len(zf)),key=lambda t:abs(zf[t]-2.45)); r0,x0=float(zr[k]),float(zi[k])
    row={'case':case,'pcb_mm':env.get('pcb',''),'battery_mm':env.get('battery',''),
         'hand_mm':env.get('hand',''),'desk':env.get('desk',0),
         'dip_dB':round(vals[i],2),'dip_GHz':round(freq[i],3),'R_245':round(r0,1),'X_245':round(x0,1)}
    rows.append(row); print("RESULT",row,flush=True)
    hfss.save_project(); hfss.release_desktop(close_projects=False)
out=os.path.join(os.path.expanduser("~"),"Documents","slot_environment_results.csv")
with open(out,"w",newline="") as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
print("CSV",out); input("Press Enter...")
