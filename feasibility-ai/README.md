# Feasibility-Aware Antenna Tool

## Purpose
Engineer gives a vague antenna spec. Tool asks missing attributes, confirms
the full spec, then gives a clear statement: YES feasible / NO infeasible /
MAYBE uncertain, with reason and smallest design change. Helps RF engineers
decide before wasting HFSS simulations. Main use: wireless keyboard/mouse
and other metal-enclosure antennas in 2.4 GHz / Bluetooth band.

## Files
- feasibility_tool.py - main tool: physics checks + surrogate + verdict
- spec_dialogue.py - ask -> confirm -> verdict dialogue flow
- feasibility_v0.py - early simple version, keep for history
- slot_environment_batch.py - HFSS PyAEDT batch: PCB/battery/hand/desk cases
- slot_cavity_batch_results.csv - HFSS training data: cavity depth x slot length
- slot_environment_results.csv - HFSS results: PCB/battery/hand/desk effects
- Cleaned_DataSet.csv - open dataset, 55,053 patch antenna samples (Zenodo 15866865, CC BY)
- train_patch_dataset.py - trains S11 model on open dataset
- patch_s11_model.pkl - trained model, test MAE 0.11 dB, R2 0.982
- build_resume_old_template.py - resume builder, not part of tool

## How to run
Python 3.12 recommended. No extra packages for main tool.
```
cd feasibility-ai
py -3.12 feasibility_tool.py 10 77
py -3.12 feasibility_tool.py 5 77
```
Arguments: cavity depth mm, slot length mm. Optional --need BW_MHz.
Output JSON, first field "statement" is the clear YES/NO/MAYBE answer.

Spec mode in Python:
```python
from feasibility_tool import spec_check
print(spec_check(max_depth=10, max_slot=80, need_bw=83.5)['statement'])
```
Dialogue demo:
```
py -3.12 spec_dialogue.py
```
Retrain patch model (needs scikit-learn):
```
pip install scikit-learn
py -3.12 train_patch_dataset.py
```
HFSS environment batch (needs Ansys HFSS Student + PyAEDT on Windows PC):
```
py -3.12 slot_environment_batch.py
```
Writes slot_environment_results.csv to Documents.

## How it works
1. Physics checks: half-wave slot length, minimum cavity depth, Chu limit.
2. Surrogate: RBF kernel model trained on HFSS cavity batch, predicts
   matched bandwidth with uncertainty growing away from training data.
3. Verdict: FEASIBLE / UNCERTAIN (run one HFSS) / INFEASIBLE + smallest fix.
4. Spec dialogue asks: frequency, bandwidth, depth, slot length,
   efficiency, S11 limit. Confirms summary before verdict.

## Known learnings (HFSS)
- Cavity depth 5 mm fails, 7.5 mm works, 10 mm safe keep-out.
- Straight slot works, U-shaped slot narrowband, rejected.
- PCB 8 mm from slot: safe. PCB 2 mm: strong detuning.
- Battery 5 mm: acceptable. Hand near slot: severe detuning/absorption.
- Desk below: negligible effect.

## Limits
- Bandwidth prediction smoothed, verify important cases in HFSS.
- Valid near depth 5-15 mm, slot 68-77 mm, 2.45 GHz.
- Hand model is a simple dielectric block, refine before product use.
- Efficiency/pattern not predicted yet. Add HFSS batches to teach more.

## For AI assistants
Read this README first. Run feasibility_tool.py for verdicts, do not guess.
When engineer spec is vague, ask missing attributes using spec_dialogue.py
questions, confirm summary, only then give verdict statement.
New HFSS data: append rows to CSVs with same columns, retrain, update zip.
