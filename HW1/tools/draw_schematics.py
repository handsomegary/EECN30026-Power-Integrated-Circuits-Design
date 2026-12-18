"""Draws the Part 1 LDO and the Part 2 module schematics as SVG (../figs/p1_schematic.svg, p2_schematic.svg),
matching the netlists; used by the legacy HTML report. The IEEE report draws its schematics with CircuiTikZ
(report/fig_p1_schematic.tex, fig_p2_schematic.tex)."""
import os
from schem import Svg, RED


FIG = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'figs')


def part1(pr=False):
    s = Svg(1010, 540)
    TOP, GND, PB, NB = 40, 510, 62, 488
    s.line((40, TOP), (985, TOP), width=2.2); s.text(44, TOP - 8, 'V<tspan font-size="9">IN</tspan> (2.7–4.3 V)', 12, bold=True)
    s.line((40, GND), (985, GND), width=2.2); s.gnd(485, GND)
    # bias: ideal IB into diode MNB; mirrors MN5 (EA tail, x100) and MNBB (x100) -> MPBD:MPB (1:4)
    s.isrc(70, TOP, 190, 'I<tspan font-size="9">B</tspan>', 'right', '1 µA (ideal)')
    s.line((70, 190), (70, 410)); s.dot(70, 380)
    s.mos(70, 440, 'n', 'right', 'MNB', '4/2 ×1')
    s.line((70, 380), (96, 380), (96, 440)); s.line((70, 470), (70, GND))
    s.line((96, 440), (96, NB)); s.dot(96, NB)
    s.mos(200, 440, 'n', 'left', 'MNBB', '4/2 ×100')
    s.line((174, 440), (174, NB)); s.dot(174, NB); s.line((200, 470), (200, GND))
    s.line((200, 410), (200, 140))
    s.mos(200, 110, 'p', 'right', 'MPBD', '32/1 ×1')
    s.line((200, 80), (200, TOP)); s.dot(200, 160); s.line((200, 160), (226, 160), (226, 110))
    s.line((226, 110), (226, PB)); s.dot(226, PB)
    # error amplifier (NMOS-input 5T OTA)
    s.mos(340, 110, 'p', 'right', 'MP3', '10/1 ×1'); s.mos(460, 110, 'p', 'left', 'MP4', '10/1 ×1')
    s.line((340, 80), (340, TOP)); s.line((460, 80), (460, TOP))
    s.line((366, 110), (434, 110)); s.dot(400, 110); s.line((340, 160), (400, 160), (400, 110)); s.dot(340, 160)
    s.mos(340, 260, 'n', 'left', 'MN1', '20/0.5 ×2'); s.mos(460, 260, 'n', 'right', 'MN2', '20/0.5 ×2')
    s.line((340, 140), (340, 230)); s.line((460, 140), (460, 230)); s.dot(460, 185)
    s.line((340, 290), (340, 320), (460, 320), (460, 290)); s.dot(400, 320)
    s.line((400, 320), (400, 410))
    s.mos(400, 440, 'n', 'left', 'MN5', '4/2 ×100'); s.line((400, 470), (400, GND))
    s.line((374, 440), (374, NB)); s.dot(374, NB)
    s.line((96, NB), (374, NB))
    s.line((486, 260), (505, 260), (505, 300)); s.text(509, 314, 'V<tspan font-size="9">REF</tspan>', 11, bold=True)
    # Miller capacitor C_M from the EA output (MB gate) to VOUT
    s.dot(552, 260); s.line((552, 260), (552, 400)); s.cap(552, 400, 450, 'C<tspan font-size="9">M</tspan>', 'left', '2 pF')
    s.line((552, 450), (552, 482), (800, 482), (800, 200)); s.dot(800, 200)
    s.text(306, 255, 'V<tspan font-size="9">FB</tspan>', 11, 'end', bold=True)
    s.text(452, 180, 'v<tspan font-size="9">EA</tspan>', 11, 'end', italic=True)
    # buffer bias MPB and PMOS source follower MB
    s.mos(590, 110, 'p', 'left', 'MPB', '32/1 ×4'); s.line((590, 80), (590, TOP))
    s.line((564, 110), (564, PB)); s.dot(564, PB); s.line((226, PB), (564, PB))
    s.line((590, 140), (590, 230)); s.dot(590, 190)
    s.mos(590, 260, 'p', 'left', 'MB', '20/0.35 ×4'); s.line((590, 290), (590, GND))
    s.line((460, 185), (540, 185), (540, 260), (564, 260))
    s.text(598, 186, 'v<tspan font-size="9">G</tspan>', 11, italic=True)
    # pass device
    s.mos(720, 110, 'p', 'left', 'MPS', '50/0.35 ×400', color=RED); s.line((720, 80), (720, TOP))
    s.line((590, 190), (660, 190), (660, 110), (694, 110))
    s.line((720, 140), (720, 200)); s.dot(720, 200)
    s.line((720, 200), (960, 200)); s.text(964, 186, 'V<tspan font-size="9">OUT</tspan>', 12, bold=True)
    # divider
    s.res(720, 200, 320, 'R1', 'right', 'rnhr1000 301.3/2'); s.dot(720, 335)
    s.line((720, 320), (720, 350)); s.res(720, 350, 450, 'R2', 'right', 'rnhr1000 200/2'); s.line((720, 450), (720, GND))
    s.line((720, 335), (690, 335), (690, 366), (290, 366), (290, 260), (314, 260))
    s.dot(870, 200); s.cap(870, 200, 280, 'C<tspan font-size="9">OUT</tspan>', 'right', '4.7 µF')
    s.res(870, 280, 360, 'R<tspan font-size="9">ESR</tspan>', 'right', '0.1 Ω'); s.line((870, 360), (870, GND))
    s.dot(960, 200); s.isrc(960, 200, 330); s.text(960, 360, 'I<tspan font-size="9">LOAD</tspan>', 11, 'middle', bold=True); s.line((960, 330), (960, GND))
    s.foot = len(s.e); s.text(40, 532, 'W/L in µm, ×m = parallel fingers. V_REF = 1.2 V (ideal). Crossing wires without a dot are not connected.', 9.5, color='#555555')
    return s


def part2(pr=False):
    s = Svg(1000, 560)
    TOP, GND = 40, 520
    s.line((40, TOP), (975, TOP), width=2.2); s.text(44, TOP - 8, 'V<tspan font-size="9">IN</tspan> = 3.3 V', 12, bold=True)
    s.line((40, GND), (975, GND), width=2.2); s.gnd(500, GND)
    # error amplifier block (transistor level as on slide 18)
    s.poly([(250, 150), (250, 250), (350, 200)], fill='#f7f7f7')
    s.text(272, 205, 'EA', 13, bold=True)
    s.text(256, 176, '+', 13, bold=True); s.text(257, 236, '−', 14, bold=True)
    s.line((250, 170), (215, 170)); s.text(211, 174, 'V<tspan font-size="9">REF</tspan>' + ('' if pr else ' = 1.2 V'), 11, 'end', bold=True)
    s.text(325, 104, 'EA: M5/M6, M10/M12, M18/M19 (slide 18)', 9.5, 'middle', color='#555555')
    s.text(325, 117, 'I<tspan font-size="8">BIAS</tspan>·EN: HP 0.5 µA, LP 0.1 µA', 9.5, 'middle', color='#555555')
    s.text(325, 130, 'MSUP opens EA supply when EN = 0', 9.5, 'middle', color='#555555')
    s.text(356, 194, 'e', 12, italic=True, bold=True)
    # e node: Cc + Rc, MEPD pull-down
    s.line((350, 200), (560, 200)); s.dot(410, 200); s.dot(480, 200)
    s.cap(410, 200, 270, 'C<tspan font-size="9">C</tspan>', 'left', 'HP 200 / LP 150 pF')
    s.res(410, 270, 360, 'R<tspan font-size="9">C</tspan>', 'left', 'HP 150 k / LP 1.5 MΩ'); s.line((410, 360), (410, GND))
    s.mos(480, 330, 'n', 'right', 'MEPD', 'gate = EN̅'); s.line((480, 200), (480, 300)); s.line((480, 360), (480, GND))
    s.line((506, 330), (526, 330))
    if pr:
        s.text(516, 354, 'EN̅', 11, 'middle', bold=True); s.text(631, 334, 'TR', 11, bold=True)
    # replica and pass device (NMOS source followers)
    s.line((560, 200), (560, 130), (574, 130))
    s.line((560, 130), (560, 85), (710, 85), (710, 130), (734, 130)); s.dot(560, 130)
    s.mos(600, 130, 'n', 'left', '', color=RED); s.text(612, 118, 'M<tspan font-size="9">rep</tspan>', 11, color=RED, bold=True)
    s.text(612, 146, 'HP 200/0.35', 9.5, color='#555555'); s.text(612, 158, 'LP 204/0.35', 9.5, color='#555555')
    s.line((600, 100), (600, TOP)); s.line((600, 160), (600, 190)); s.dot(600, 190)
    s.text(656, 184, 'V<tspan font-size="9">rep</tspan>', 11, color=RED, bold=True)
    s.res(600, 190, 270, 'R<tspan font-size="9">1,2</tspan>', 'right', 'HP 30 kΩ / LP 1.2 kΩ'); s.line((600, 270), (600, 300))
    s.mos(600, 330, 'n', 'right', 'M14', 'gate = TR'); s.line((600, 360), (600, GND))
    s.mos(760, 130, 'n', 'left', ''); s.text(772, 118, 'M<tspan font-size="9">1,2</tspan>', 11, bold=True)
    s.text(772, 146, 'HP 5000/0.35', 9.5, color='#555555'); s.text(772, 158, 'LP 204/0.35', 9.5, color='#555555')
    s.line((760, 100), (760, TOP)); s.line((760, 160), (760, 220)); s.dot(760, 220)
    s.line((760, 220), (955, 220)); s.text(958, 206, 'V<tspan font-size="9">OUT</tspan>', 12, bold=True)
    s.line((760, 220), (760, 300)); s.mos(760, 330, 'n', 'right', 'M17', 'HP ×4 / LP ×20'); s.line((760, 360), (760, GND))
    s.dot(860, 220); s.cap(860, 220, 300, 'C<tspan font-size="9">OUT</tspan>', 'right', '0.1 µF'); s.text(876, 288, '(shared)', 9.5, color='#555555'); s.line((860, 300), (860, GND))
    s.dot(945, 220); s.isrc(945, 220, 330); s.text(945, 352, 'I<tspan font-size="9">LOAD</tspan>', 11, 'middle', bold=True); s.line((945, 330), (945, GND))
    # MUX: 1 = Vrep, 0 = Vout, output -> EA (-)
    s.poly([(150, 300), (200, 315), (200, 365), (150, 380)], fill='#f7f7f7')
    s.text(156, 322, '1', 10); s.text(156, 370, '0', 10); s.text(175, 398, 'MUX', 9.5, 'middle', bold=True)
    s.line((200, 340), (225, 340), (225, 230), (250, 230))
    s.line((600, 190), (650, 190), (650, 440), (120, 440), (120, 318), (150, 318)); s.dot(650, 190)
    s.line((760, 260), (690, 260), (690, 460), (100, 460), (100, 365), (150, 365)); s.dot(760, 260)
    # transition logic
    s.rect(40, 60, 170, 82, dash='4 3')
    if pr:
        s.text(125, 96, 'Transition', 10, 'middle', bold=True); s.text(125, 118, 'logic', 10, 'middle', bold=True)
    else:
        s.text(125, 78, 'Transition logic (CMOS)', 10, 'middle', bold=True)
    s.text(125, 95, 'latch: S = EN·EN̅<tspan font-size="8">o</tspan>, R = EN̅', 9.5, 'middle')
    s.text(125, 110, 'TR = EN·EN<tspan font-size="8">o</tspan>·Q̅', 9.5, 'middle')
    s.text(125, 125, 'EN<tspan font-size="8">o</tspan> = other module enable', 9, 'middle', color='#555555')
    s.line((175, 142), (175, 307)); s.text(181, 290, 'SEL' if pr else 'SEL = TR', 9.5, bold=True)
    s.foot = len(s.e); s.text(40, 545, 'One module shown; HP and LP are identical apart from the listed values. TR also turns on M14 (replica load only during a transition). L = 0.35 µm (LMIN) instead of 0.34 µm.', 9.5, color='#555555')
    return s


def write(part, name):
    open(os.path.join(FIG, name + '.svg'), 'w', encoding='utf-8').write(part(False).svg())


if __name__ == '__main__':
    write(part1, 'p1_schematic'); write(part2, 'p2_schematic'); print('ok')
