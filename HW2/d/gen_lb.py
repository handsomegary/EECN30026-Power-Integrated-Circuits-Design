"""Generate the loop-break copies bgd_lb1.inc (break at the MTOP gate) and bgd_lb2.inc (break at the OP2 feedback gate) from bgd.inc."""
s=open('bgd.inc',encoding='utf-8').read()
def sub(t,a,b):
    assert a in t, a
    return t.replace(a,b,1)
b1=sub(s,'.subckt bgd vdd vss vref','.subckt bgd_lb1 vdd vss vref acin'); b1=sub(b1,'.ends bgd','.ends bgd_lb1')
b1=sub(b1,"mtop vref gt  vdd vdd","mtop vref gm  vdd vdd")
b1=sub(b1,"* ---------- bias","* loop break at the MTOP gate : OP1 output gt -> gm (L = 1e13 H; gm drives only the MTOP gate)\nlbk gt gm 1e13\ncbk gm acin 1g\n* ---------- bias")
open('bgd_lb1.inc','w',encoding='utf-8').write(b1)
b2=sub(s,'.subckt bgd vdd vss vref','.subckt bgd_lb2 vdd vss vref acin'); b2=sub(b2,'.ends bgd','.ends bgd_lb2')
b2=sub(b2,"m21  a2  p2  t2  t2","m21  a2  gfb t2  t2")
b2=sub(b2,"* ---------- start-up","* loop break at the OP2 feedback gate : p2 -> gfb (L = 1e13 H)\nlbk p2 gfb 1e13\ncbk gfb acin 1g\n* ---------- start-up")
open('bgd_lb2.inc','w',encoding='utf-8').write(b2)
print('lb1, lb2 written')
