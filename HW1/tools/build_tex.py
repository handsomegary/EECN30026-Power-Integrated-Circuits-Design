"""Builds report/report.pdf from report/hw1_report.tex (IEEEtran, journal mode).

    python tools/build_tex.py [--png]

Runs pdflatex at least twice, until cross-references settle (plus bibtex if the source uses \\bibliography), then rewrites the PDF document
information so Author / Creator / Producer read "anonymous" and no dates are stored. With --png every
page is also rendered to report/pages/page-N.png (pdftoppm, 110 dpi) for a visual check.
Requires a TeX distribution with IEEEtran.cls and the Python package pypdf."""
import os, re, shutil, subprocess, sys
from pypdf import PdfReader, PdfWriter

HW = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REP = os.path.join(HW, 'report')
JOB = 'hw1_report'


def run(cmd):
    r = subprocess.run(cmd, cwd=REP, capture_output=True, text=True, errors='replace')
    if r.returncode:
        print(r.stdout[-3000:]); raise SystemExit(f'{cmd[0]} failed ({r.returncode})')


def main():
    tex = open(os.path.join(REP, JOB + '.tex'), encoding='utf-8').read()
    latex = ['pdflatex', '-interaction=nonstopmode', '-halt-on-error', JOB + '.tex']
    run(latex)
    if re.search(r'^\s*\\bibliography\{', tex, re.M):
        run(['bibtex', JOB]); run(latex)
    for _ in range(3):   # rerun while cross-references are still settling
        run(latex)
        log = open(os.path.join(REP, JOB + '.log'), encoding='latin-1').read()
        if 'Rerun to get' not in log:
            break
    warn = re.findall(r'^(Overfull|Underfull) \\[hv]box.*$', log, re.M)
    undef = re.findall(r'LaTeX Warning: (?:Reference|Citation) .* undefined', log)
    over = [l for l in re.findall(r'^Overfull \\[hv]box.*$', log, re.M)]
    print(f'overfull boxes: {len(over)}, underfull: {len(warn) - len(over)}, undefined refs: {len(undef)}')
    for l in over: print('  ', l)

    rd = PdfReader(os.path.join(REP, JOB + '.pdf'))
    wr = PdfWriter(clone_from=rd)
    wr.metadata = None
    # links stay clickable but carry no colour or border (black-and-white page outside the figures)
    from pypdf.generic import NameObject, ArrayObject, NumberObject
    for page in wr.pages:
        for ref in page.get('/Annots') or []:
            an = ref.get_object()
            if an.get('/Subtype') == '/Link':
                an.pop('/C', None)
                an[NameObject('/Border')] = ArrayObject([NumberObject(0)] * 3)
    wr.add_metadata({'/Title': 'HW1: Conventional LDO and HP/LP Dual-Mode LDO',
                     '/Author': 'anonymous', '/Creator': 'anonymous', '/Producer': 'anonymous'})
    out = os.path.join(REP, 'report.pdf')
    with open(out, 'wb') as f:
        wr.write(f)
    os.remove(os.path.join(REP, JOB + '.pdf'))
    for ext in ('.aux', '.out', '.bbl', '.blg', '.log'):   # the log holds local TeX paths
        if os.path.exists(os.path.join(REP, JOB + ext)): os.remove(os.path.join(REP, JOB + ext))
    print(out, len(rd.pages), 'pages')

    if '--png' in sys.argv:
        pages = os.path.join(REP, 'pages'); shutil.rmtree(pages, ignore_errors=True); os.makedirs(pages)
        subprocess.run(['pdftoppm', '-r', '110', '-png', out, os.path.join(pages, 'page')], check=True)


if __name__ == '__main__':
    main()
