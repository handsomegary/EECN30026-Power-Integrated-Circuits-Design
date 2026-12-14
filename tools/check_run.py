"""Check an HSPICE run folder: .lis errors/warnings/conclusion and measurement values."""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hsp  # noqa: E402

run = sys.argv[1]
chk = hsp.lis_check(run)
meas = hsp.all_meas(run)
summ = {
    'run': run,
    'concluded': chk['concluded'],
    'aborted': chk['aborted'],
    'n_errors': len(chk['errors']),
    'n_warnings': len(chk['warnings']),
    'errors': chk['errors'][:20],
    'warnings_sample': sorted(set(w.strip() for w in chk['warnings']))[:15],
    'meas': meas,
}
with open(os.path.join(run, 'check_summary.json'), 'w') as f:
    json.dump(summ, f, indent=1)
status = 'OK' if (chk['concluded'] and not chk['errors'] and not chk['aborted']) else 'CHECK'
print(f"STATUS={status} concluded={chk['concluded']} errors={len(chk['errors'])} warnings={len(chk['warnings'])}")
for e in chk['errors'][:10]:
    print('  ERR:', e)
for w in summ['warnings_sample'][:8]:
    print('  WARN:', w)
for fn, rows in meas.items():
    for i, row in enumerate(rows[:12]):
        print(f'  {fn}[{i}]:', ', '.join(f'{k}={v:.6g}' if isinstance(v, float) else f'{k}={v}' for k, v in row.items()))
    if len(rows) > 12:
        print(f'  ... {len(rows)} rows')
