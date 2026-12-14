"""Write chk_ldo_<W>u.inc: copies of ldo_core_hw2c.inc with a different MOS Miller-cap size (W = L), for chk_cmsize.sp."""
s = open('ldo_core_hw2c.inc', encoding='utf-8').read()
for w in ('16', '20', '24'):
    t = s.replace('MCM   vout vea  vout vout P_33 w=20u l=20u', f'MCM   vout vea  vout vout P_33 w={w}u l={w}u')
    t = t.replace('.subckt ldo_core_hw2c ', f'.subckt ldo_core_hw2c_{w}u ').replace('.ends ldo_core_hw2c', f'.ends ldo_core_hw2c_{w}u')
    assert t.count(f'w={w}u l={w}u') == 1
    open(f'chk_ldo_{w}u.inc', 'w', encoding='utf-8').write(t)
print('chk_ldo_16u/20u/24u written')
