"""Minimal SVG schematic primitives for the HW1 report figures (vector)."""

INK = '#191919'
RED = '#c0392b'


class Svg:
    def __init__(self, w, h):
        self.w, self.h, self.e = w, h, []

    def line(self, *pts, color=INK, width=1.6, dash=None):
        d = ' '.join(f'{x},{y}' for x, y in pts)
        ds = f' stroke-dasharray="{dash}"' if dash else ''
        self.e.append(f'<polyline points="{d}" fill="none" stroke="{color}" stroke-width="{width}"{ds} stroke-linejoin="round" stroke-linecap="round"/>')

    def dot(self, x, y):
        self.e.append(f'<circle cx="{x}" cy="{y}" r="3.2" fill="{INK}"/>')

    def text(self, x, y, s, size=12, anchor='start', color=INK, italic=False, bold=False):
        st = (' font-style="italic"' if italic else '') + (' font-weight="bold"' if bold else '')
        self.e.append(f'<text x="{x}" y="{y}" font-family="Helvetica,Arial,sans-serif" font-size="{size}" text-anchor="{anchor}" fill="{color}"{st}>{s}</text>')

    def rect(self, x, y, w, h, color=INK, fill='none', dash=None, rx=4):
        ds = f' stroke-dasharray="{dash}"' if dash else ''
        self.e.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{color}" stroke-width="1.4"{ds}/>')

    def poly(self, pts, fill='none', color=INK):
        d = ' '.join(f'{x},{y}' for x, y in pts)
        self.e.append(f'<polygon points="{d}" fill="{fill}" stroke="{color}" stroke-width="1.6"/>')

    # ---- devices -------------------------------------------------------------
    def mos(self, x, y, kind='n', gate='left', label='', sub='', color=INK):
        """Channel centred at (x, y). Terminals: top (x, y-30), bottom (x, y+30), gate (x-/+26, y).
        NMOS: drain top, source bottom. PMOS: source top, drain bottom (gate bubble)."""
        s = -1 if gate == 'left' else 1
        cx = x + s * 8            # channel line
        gx = x + s * 14           # gate plate
        self.line((x, y - 30), (x, y - 16), (cx, y - 16), color=color)
        self.line((x, y + 30), (x, y + 16), (cx, y + 16), color=color)
        self.line((cx, y - 20), (cx, y + 20), color=color, width=2.4)
        self.line((gx, y - 16), (gx, y + 16), color=color, width=2.0)
        if kind == 'p':
            bx = gx + s * 4
            self.e.append(f'<circle cx="{bx}" cy="{y}" r="3.6" fill="white" stroke="{color}" stroke-width="1.4"/>')
            self.line((bx + s * 3.6, y), (x + s * 26, y), color=color)
            # source arrow (into channel) on top terminal
            self.poly([(x - s * 1, y - 16), (x - s * -6, y - 20), (x - s * -6, y - 12)], fill=color, color=color)
        else:
            self.line((gx, y), (x + s * 26, y), color=color)
            # source arrow (out of channel) on bottom terminal
            self.poly([(x, y + 16), (x + s * 7, y + 12), (x + s * 7, y + 20)], fill=color, color=color)
        if label:
            lx = x - s * 8
            self.text(lx, y - 2, label, 11, 'end' if s == 1 else 'start', color=color, bold=True)
            if sub:
                self.text(lx, y + 12, sub, 9.5, 'end' if s == 1 else 'start', color='#555555')

    def res(self, x, y1, y2, label='', side='right', sub=''):
        n, amp = 6, 6
        h = (y2 - y1 - 16) / n
        pts = [(x, y1), (x, y1 + 8)]
        for i in range(n):
            pts.append((x + (amp if i % 2 == 0 else -amp), y1 + 8 + h * (i + 0.5)))
        pts += [(x, y2 - 8), (x, y2)]
        self.line(*pts)
        if label:
            dx = 12 if side == 'right' else -12
            self.text(x + dx, (y1 + y2) / 2 + 1, label, 11, 'start' if side == 'right' else 'end', bold=True)
            if sub:
                self.text(x + dx, (y1 + y2) / 2 + 14, sub, 9.5, 'start' if side == 'right' else 'end', color='#555555')

    def cap(self, x, y1, y2, label='', side='right', sub=''):
        m = (y1 + y2) / 2
        self.line((x, y1), (x, m - 4)); self.line((x, m + 4), (x, y2))
        self.line((x - 12, m - 4), (x + 12, m - 4), width=2.2); self.line((x - 12, m + 4), (x + 12, m + 4), width=2.2)
        if label:
            dx = 16 if side == 'right' else -16
            self.text(x + dx, m + 1, label, 11, 'start' if side == 'right' else 'end', bold=True)
            if sub:
                self.text(x + dx, m + 14, sub, 9.5, 'start' if side == 'right' else 'end', color='#555555')

    def isrc(self, x, y1, y2, label='', side='right', sub=''):
        m = (y1 + y2) / 2
        self.line((x, y1), (x, m - 14)); self.line((x, m + 14), (x, y2))
        self.e.append(f'<circle cx="{x}" cy="{m}" r="14" fill="white" stroke="{INK}" stroke-width="1.6"/>')
        self.line((x, m - 8), (x, m + 8))
        self.poly([(x, m + 9), (x - 4, m + 2), (x + 4, m + 2)], fill=INK)
        if label:
            dx = 20 if side == 'right' else -20
            self.text(x + dx, m + 1, label, 11, 'start' if side == 'right' else 'end', bold=True)
            if sub:
                self.text(x + dx, m + 14, sub, 9.5, 'start' if side == 'right' else 'end', color='#555555')

    def vsrc(self, x, y1, y2, label='', side='right'):
        m = (y1 + y2) / 2
        self.line((x, y1), (x, m - 14)); self.line((x, m + 14), (x, y2))
        self.e.append(f'<circle cx="{x}" cy="{m}" r="14" fill="white" stroke="{INK}" stroke-width="1.6"/>')
        self.text(x, m - 2, '+', 11, 'middle'); self.text(x, m + 10, '−', 11, 'middle')
        if label:
            self.text(x + (20 if side == 'right' else -20), m + 4, label, 11, 'start' if side == 'right' else 'end', bold=True)

    def gnd(self, x, y):
        self.line((x - 10, y), (x + 10, y), width=1.8); self.line((x - 6, y + 4), (x + 6, y + 4)); self.line((x - 2, y + 8), (x + 2, y + 8))

    def svg(self, font_scale=1.0, width='100%'):
        """font_scale enlarges every font size (incl. sub/superscript tspans) for print at a small width."""
        body = ''.join(self.e)
        if font_scale != 1.0:
            import re
            body = re.sub(r'font-size="([0-9.]+)"', lambda m: f'font-size="{float(m.group(1)) * font_scale:.1f}"', body)
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" width="{width}">' + body + '</svg>')
