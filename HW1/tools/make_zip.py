"""Packs the HW1 submission: report.pdf + netlists (model file excluded) into report/<SCHOOL>_<STUDENTID>_hw1.zip."""
import os, zipfile, glob

HW = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TAG = 'SCHOOL_STUDENTID_hw1'          # replace with University_StudentID_hw1 before submitting
NET = os.path.join(HW, 'netlist')
README = """HW1 netlists (HSPICE). Run each tb_*.sp from this folder.
The model is included as  .lib '../models/cic018.l' TT  (CIC 0.18 um; the model file is not included).
Part I : ldo_core.inc  + tb_ac_grid, tb_ac_slide, tb_ac_cm, tb_ac_cout, tb_psr, tb_loadreg, tb_linereg, tb_op,
         tb_tran, tb_tran_fast, tb_tran_esr; design sweep tb_sweep_buf_cm
Part II: hplp_module.inc + tb_p2_ac_hp, tb_p2_ac_lp, tb_p2_dc, tb_p2_op, tb_p2_tran;
         design sweeps tb_p2_sweep_comp_hp, tb_p2_sweep_comp_lp
Loop gain uses HSPICE .LSTB (0 V probe source); tb_ac_slide uses the lecture L/C loop break for comparison.
"""
out = os.path.join(HW, 'report', TAG + '.zip')
files = [os.path.join(NET, x) for x in ('ldo_core.inc', 'hplp_module.inc')] + sorted(glob.glob(os.path.join(NET, 'tb_*.sp')))
with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as z:
    z.write(os.path.join(HW, 'report', 'report.pdf'), f'{TAG}/report.pdf')
    for fp in files:
        z.write(fp, f'{TAG}/netlist/{os.path.basename(fp)}')
    z.writestr(f'{TAG}/netlist/README.txt', README)
print(out, len(files) + 2, 'entries')
