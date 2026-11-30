"""Genera el esquemático de KiCad 7 (PWM_Motor_LED.kicad_sch) con símbolos de las bibliotecas oficiales."""
import uuid
import math
import sexp as S
from sexp import Sym

L = '/usr/share/kicad/symbols/'
PROY = 'PWM_Motor_LED'
ROOT = str(uuid.uuid5(uuid.NAMESPACE_DNS, 'ucsa-pwm-root'))
_n = [0]


def U():
    _n[0] += 1
    return str(uuid.uuid5(uuid.NAMESPACE_DNS, f'ucsa-pwm-{_n[0]}'))


LIBS = {
    'Device:R': ('Device', 'R'), 'Device:C': ('Device', 'C'), 'Device:C_Polarized': ('Device', 'C_Polarized'),
    'Device:D': ('Device', 'D'), 'Device:D_Schottky': ('Device', 'D_Schottky'), 'Device:LED': ('Device', 'LED'),
    'Device:R_Potentiometer': ('Device', 'R_Potentiometer'), 'Device:Fuse': ('Device', 'Fuse'),
    'Connector:Screw_Terminal_01x02': ('Connector', 'Screw_Terminal_01x02'),
    'Jumper:Jumper_2_Bridged': ('Jumper', 'Jumper_2_Bridged'), 'Timer:NE555D': ('Timer', 'NE555D'),
    'Transistor_FET:BUZ11': ('Transistor_FET', 'BUZ11'), 'Transistor_BJT:PN2222A': ('Transistor_BJT', 'PN2222A'),
    'power:GND': ('power', 'GND'), 'power:+12V': ('power', '+12V'), 'power:PWR_FLAG': ('power', 'PWR_FLAG'),
    'Mechanical:MountingHole': ('Mechanical', 'MountingHole'),
}
SYMS = {k: S.lib_symbol(L + a + '.kicad_sym', b) for k, (a, b) in LIBS.items()}
PINS = {k: {p[0]: p for p in S.pins(v)} for k, v in SYMS.items()}

items, insts, wires, labels, texts = [], [], [], [], []
INSTS = []
pinpts = []                                   # (x, y) de todos los pines (para uniones)
FP = 'UCSA_PWM:'


def xform(px, py, x, y, rot, mirror):
    if mirror == 'y':
        px = -px
    if mirror == 'x':
        py = -py
    a = math.radians(rot)
    rx = px * math.cos(a) - py * math.sin(a)
    ry = px * math.sin(a) + py * math.cos(a)
    return round(x + rx, 3), round(y - ry, 3)


PID = {'Reference': 0, 'Value': 1, 'Footprint': 2, 'Datasheet': 3}


def prop(name, val, x, y, hide=False, just=None, size=1.27, ang=0):
    eff = [Sym('effects'), [Sym('font'), [Sym('size'), size, size]]]
    if just and just != 'center':
        eff.append([Sym('justify')] + [Sym(j) for j in just.split()])
    if hide:
        eff.append(Sym('hide'))
    return [Sym('property'), name, val, [Sym('id'), PID[name]], [Sym('at'), x, y, ang], eff]


def sym(lib, ref, val, fp, x, y, rot=0, mirror=None, refpos=None, valpos=None, ds='~'):
    pins = {}
    for nu, (n, nm, px, py, a, ln) in PINS[lib].items():
        pins[nu] = xform(px, py, x, y, rot, mirror)
        pins[nm] = pins[nu]
        pinpts.append(pins[nu])
    pw = ref.startswith('#')
    fa = 90 if rot in (90, 270) else 0
    rp = refpos or (x + 2.54, y - 1.27, 'left')
    vp = valpos or (x + 2.54, y + 1.27, 'left')
    if rot == 90:                      # KiCad invierte la justificación al girar el texto 180°
        sw = {'left': 'right', 'right': 'left'}
        rp = (rp[0], rp[1], sw.get(rp[2], rp[2])) if len(rp) > 2 else rp
        vp = (vp[0], vp[1], sw.get(vp[2], vp[2])) if len(vp) > 2 else vp
    e = [Sym('symbol'), [Sym('lib_id'), lib], [Sym('at'), x, y, rot]]
    if mirror:
        e.append([Sym('mirror'), Sym(mirror)])
    e += [[Sym('unit'), 1], [Sym('in_bom'), Sym('no' if pw else 'yes')], [Sym('on_board'), Sym('no' if pw else 'yes')],
          [Sym('uuid'), Sym(U())],
          prop('Reference', ref, rp[0], rp[1], hide=pw, just=rp[2] if len(rp) > 2 else None, ang=fa),
          prop('Value', val, vp[0], vp[1], just=vp[2] if len(vp) > 2 else None, ang=fa),
          prop('Footprint', (FP + fp) if fp else '', x, y, hide=True),
          prop('Datasheet', ds, x, y, hide=True)]
    for nu in PINS[lib]:
        e.append([Sym('pin'), nu, [Sym('uuid'), Sym(U())]])
    insts.append(e)
    INSTS.append((str(S.find(e, 'uuid')[0][1]), ref, val, (FP + fp) if fp else ''))
    return pins


_pw = [0]


def pwr(kind, x, y):
    _pw[0] += 1
    lib = {'GND': 'power:GND', '+12V': 'power:+12V', 'FLAG': 'power:PWR_FLAG'}[kind]
    ref = ('#FLG%02d' if kind == 'FLAG' else '#PWR%02d') % _pw[0]
    val = {'GND': 'GND', '+12V': '+12V', 'FLAG': 'PWR_FLAG'}[kind]
    if kind == 'GND':
        vp = (x, y + 3.81, 'center')
    else:
        vp = (x, y - 3.81, 'center')
    sym(lib, ref, val, '', x, y, refpos=(x, y, 'center'), valpos=vp)


def W(*pts):
    for a, b in zip(pts[:-1], pts[1:]):
        wires.append((tuple(map(lambda v: round(v, 3), a)), tuple(map(lambda v: round(v, 3), b))))


def lab(name, x, y, rot=0):
    labels.append((name, round(x, 3), round(y, 3), rot))


def txt(t, x, y, size=2.0, bold=True):
    texts.append((t, x, y, size, bold))


# =====================================================================================
#  A · ALIMENTACIÓN Y PROTECCIÓN
# =====================================================================================
txt('ALIMENTACIÓN Y PROTECCIÓN', 25.4, 38.1)
J1 = sym('Connector:Screw_Terminal_01x02', 'J1', '12 V', 'TB_2P_5.08', 30.48, 50.8, mirror='y',
         refpos=(27.94, 46.99, 'right'), valpos=(27.94, 57.15, 'right'))
F1 = sym('Device:Fuse', 'F1', 'T3.15A (392)', 'Fuse_392_P5.08', 45.72, 50.8, rot=90,
         refpos=(45.72, 46.99, 'center'), valpos=(45.72, 54.61, 'center'))
W(J1['1'], F1['1']); lab('VIN', 37.0, 50.8)
D1 = sym('Device:D_Schottky', 'D1', '1N5822', 'D_DO201_P15.24', 60.96, 58.42, rot=270,
         refpos=(63.5, 57.15, 'left'), valpos=(63.5, 59.69, 'left'))
C1 = sym('Device:C_Polarized', 'C1', '470µF 25V', 'CP_D10_P5.00', 76.2, 58.42,
         refpos=(78.74, 57.15, 'left'), valpos=(78.74, 59.69, 'left'))
WJ = sym('Jumper:Jumper_2_Bridged', 'W1', 'Puente', 'Jumper_W1_P10.16', 96.52, 50.8,
         refpos=(96.52, 46.99, 'center'), valpos=(96.52, 53.34, 'center'))
W(F1['2'], (60.96, 50.8), (76.2, 50.8), WJ['1'])
W(D1['K'], (60.96, 50.8)); W(C1['1'], (76.2, 50.8))
pwr('+12V', 53.34, 50.8); pwr('FLAG', 68.58, 50.8)
pwr('GND', 60.96, D1['A'][1]); pwr('GND', 76.2, C1['2'][1])
W(J1['2'], (38.1, 53.34), (38.1, 63.5)); pwr('GND', 38.1, 63.5)
W((38.1, 63.5), (30.48, 63.5)); pwr('FLAG', 30.48, 63.5)
W(WJ['2'], (106.68, 50.8)); pwr('+12V', 106.68, 50.8)
txt('D1 en paralelo inverso: con la polaridad invertida conduce y quema F1.', 25.4, 69.85, 1.27, False)
txt('W1: puente de alambre del lado de componentes.', 25.4, 72.39, 1.27, False)

# =====================================================================================
#  B · OSCILADOR PWM (NE555, ~1,4 kHz)
# =====================================================================================
txt('OSCILADOR PWM (NE555)', 137.16, 38.1)
U1 = sym('Timer:NE555D', 'U1', 'NE555', 'DIP-8_W7.62mm', 170.18, 78.74,
         refpos=(172.72, 66.04, 'left'), valpos=(172.72, 91.44, 'left'))
W(U1['8'], (170.18, 63.5)); pwr('+12V', 170.18, 63.5)
W(U1['1'], (170.18, 93.98)); pwr('GND', 170.18, 93.98)
W(U1['4'], (152.4, 83.82)); pwr('+12V', 152.4, 83.82)
W(U1['5'], (144.78, 78.74)); lab('CV', 147.32, 78.74)
C3 = sym('Device:C', 'C3', '10nF', 'C_Disc_P5.08', 144.78, 82.55, refpos=(142.24, 81.28, 'right'), valpos=(142.24, 83.82, 'right'))
pwr('GND', 144.78, C3['2'][1])
W(U1['2'], (152.4, 73.66)); lab('TH', 152.4, 73.66, 180)
C2 = sym('Device:C', 'C2', '100nF', 'C_Disc_P5.08', 154.94, 60.96, refpos=(152.4, 59.69, 'right'), valpos=(152.4, 62.23, 'right'))
pwr('+12V', 154.94, C2['1'][1]); pwr('GND', 154.94, C2['2'][1])
W(U1['3'], (187.96, 73.66)); lab('OUT', 185.42, 73.66)
# descarga / carga
W(U1['7'], (205.74, 78.74)); lab('DIS', 190.5, 78.74)
R1 = sym('Device:R', 'R1', '1k', 'R_Axial_P10.16', 198.12, 68.58, refpos=(200.66, 67.31, 'left'), valpos=(200.66, 69.85, 'left'))
W(R1['2'], (198.12, 78.74)); W(R1['1'], (198.12, 62.23)); pwr('+12V', 198.12, 62.23)
D2 = sym('Device:D', 'D2', '1N4148', 'D_DO35_P7.62', 213.36, 71.12, rot=180,
         refpos=(213.36, 67.31, 'center'), valpos=(213.36, 74.93, 'center'))
D3 = sym('Device:D', 'D3', '1N4148', 'D_DO35_P7.62', 213.36, 86.36,
         refpos=(213.36, 82.55, 'center'), valpos=(213.36, 90.17, 'center'))
W((205.74, 78.74), (205.74, 71.12), D2['A']); W((205.74, 78.74), (205.74, 86.36), D3['K'])
RV1 = sym('Device:R_Potentiometer', 'RV1', '100k lin', 'Pot_16mm', 228.6, 78.74, mirror='x',
          refpos=(222.25, 77.47, 'right'), valpos=(222.25, 80.01, 'right'))
W(D2['K'], (228.6, 71.12), RV1['3']); lab('PA', 220.98, 71.12)
W(D3['A'], (228.6, 86.36), RV1['1']); lab('PB', 220.98, 86.36)
W(RV1['2'], (238.76, 78.74), (238.76, 99.06))
C4 = sym('Device:C', 'C4', '10nF poliéster', 'C_Rect_P5.08', 238.76, 102.87, refpos=(241.3, 101.6, 'left'), valpos=(241.3, 104.14, 'left'))
pwr('GND', 238.76, C4['2'][1])
W(U1['6'], (190.5, 83.82), (190.5, 99.06), (238.76, 99.06)); lab('TH', 210.82, 99.06)
txt('Ciclo útil = carga por D2 (lado PA) / descarga por D3 (lado PB) del potenciómetro', 137.16, 116.84, 1.27, False)
txt('f ≈ 1,44 / ((R1 + RV1) · C4) ≈ 1,4 kHz', 137.16, 119.38, 1.27, False)

# =====================================================================================
#  C · ETAPA DE POTENCIA Y LED DEL PWM
# =====================================================================================
txt('ETAPA DE POTENCIA', 259.08, 38.1)
W((261.62, 73.66), (266.7, 73.66)); lab('OUT', 261.62, 73.66)
R2 = sym('Device:R', 'R2', '100Ω', 'R_Axial_P10.16', 274.32, 73.66, rot=90,
         refpos=(274.32, 69.85, 'center'), valpos=(274.32, 77.47, 'center'))
W((266.7, 73.66), R2['1'])
Q1 = sym('Transistor_FET:BUZ11', 'Q1', 'IRFZ44N', 'TO-220_Vertical', 294.64, 73.66,
         refpos=(299.72, 72.39, 'left'), valpos=(299.72, 74.93, 'left'))
W(R2['2'], (284.48, 73.66), Q1['G']); lab('GATE', 279.4, 73.66)
R3 = sym('Device:R', 'R3', '10k', 'R_Axial_P10.16', 284.48, 81.28, refpos=(287.02, 80.01, 'left'), valpos=(287.02, 82.55, 'left'))
W(R3['1'], (284.48, 73.66)); pwr('GND', 284.48, R3['2'][1])
W(Q1['S'], (297.18, 83.82)); pwr('GND', 297.18, 83.82)
D4 = sym('Device:D_Schottky', 'D4', '1N5822', 'D_DO201_P15.24', 309.88, 55.88, rot=270,
         refpos=(312.42, 54.61, 'left'), valpos=(312.42, 57.15, 'left'))
W(Q1['D'], (297.18, 63.5), (320.04, 63.5), (320.04, 58.42))
W(D4['A'], (309.88, 63.5)); lab('MOTOR-', 299.72, 63.5)
W(D4['K'], (309.88, 48.26)); pwr('+12V', 309.88, 48.26)
J2 = sym('Connector:Screw_Terminal_01x02', 'J2', 'Motor', 'TB_2P_5.08', 330.2, 58.42, mirror='x',
         refpos=(332.74, 53.34, 'left'), valpos=(332.74, 62.23, 'left'))
W((320.04, 58.42), J2['1'])
W(J2['2'], (322.58, 55.88), (322.58, 50.8)); pwr('+12V', 322.58, 50.8)
txt('M+', 335.28, 56.52, 1.27, False); txt('M−', 335.28, 59.06, 1.27, False)
# LED del PWM
W((266.7, 73.66), (266.7, 88.9))
R4 = sym('Device:R', 'R4', '1k', 'R_Axial_P10.16', 266.7, 92.71, refpos=(269.24, 91.44, 'left'), valpos=(269.24, 93.98, 'left'))
LED1 = sym('Device:LED', 'LED1', 'amarillo', 'LED_D5.0mm', 266.7, 104.14, rot=90,
           refpos=(269.24, 102.87, 'left'), valpos=(269.24, 105.41, 'left'))
W(R4['2'], LED1['A']); lab('LEDA', 266.7, 98.43, 0)
W(LED1['K'], (266.7, 110.49)); pwr('GND', 266.7, 110.49)
txt('D4: rueda libre del motor', 259.08, 116.84, 1.27, False)

# =====================================================================================
#  D · INDICADOR DE VELOCIDAD (5 LED)
# =====================================================================================
txt('INDICADOR DE VELOCIDAD (5 LED)', 25.4, 142.24)
W((30.48, 160.02), (36.83, 160.02)); lab('OUT', 30.48, 160.02)
R5 = sym('Device:R', 'R5', '4,7k', 'R_Axial_P10.16', 40.64, 160.02, rot=90,
         refpos=(40.64, 156.21, 'center'), valpos=(40.64, 163.83, 'center'))
C5 = sym('Device:C_Polarized', 'C5', '22µF 25V', 'CP_D5.0_P2.50', 50.8, 167.64,
         refpos=(48.26, 166.37, 'right'), valpos=(48.26, 168.91, 'right'))
Q2 = sym('Transistor_BJT:PN2222A', 'Q2', '2N2222', 'TO-92_Inline_B2', 58.42, 160.02,
         refpos=(63.5, 158.75, 'left'), valpos=(63.5, 161.29, 'left'))
W(R5['2'], (50.8, 160.02), Q2['B']); W(C5['1'], (50.8, 160.02)); lab('FILT', 45.72, 160.02)
pwr('GND', 50.8, C5['2'][1])
W(Q2['C'], (60.96, 149.86)); pwr('+12V', 60.96, 149.86)
X0S = [91.44 + 43.18 * i for i in range(5)]
W(Q2['E'], (60.96, 208.28), (X0S[-1], 208.28)); lab('BUS', 66.04, 208.28)
RT = ['1,2k', '4,7k', '8,2k', '10k', '12k']
COL = ['verde', 'verde', 'amarillo', 'amarillo', 'rojo']
for i, x0 in enumerate(X0S):
    n = i + 1
    rb = sym('Device:R', f'RB{n}', '1k', 'R_Axial_P7.62', x0 - 7.62, 195.58,
             refpos=(x0 - 10.16, 194.31, 'right'), valpos=(x0 - 10.16, 196.85, 'right'))
    rt = sym('Device:R', f'RT{n}', RT[i], 'R_Axial_P7.62', x0, 199.39,
             refpos=(x0 + 2.54, 198.12, 'left'), valpos=(x0 + 2.54, 200.66, 'left'))
    q = sym('Transistor_BJT:PN2222A', f'Q{n + 2}', '2N2222', 'TO-92_Inline', x0 + 10.16, 187.96,
            refpos=(x0 + 15.24, 186.69, 'left'), valpos=(x0 + 15.24, 189.23, 'left'))
    W((x0 - 7.62, rb['1'][1]), (x0 - 7.62, 187.96), q['B'])
    W(rt['1'], (x0, 187.96)); lab(f'QB{n}', x0 + 1.27, 187.96)
    W(rt['2'], (x0, 208.28))
    pwr('GND', x0 - 7.62, rb['2'][1])
    W(q['E'], (x0 + 12.7, 195.58)); pwr('GND', x0 + 12.7, 195.58)
    led = sym('Device:LED', f'L{n}', COL[i], 'LED_D5.0mm', x0 + 12.7, 175.26, rot=90,
              refpos=(x0 + 15.24, 173.99, 'left'), valpos=(x0 + 15.24, 176.53, 'left'))
    W(led['K'], q['C']); lab(f'LK{n}', x0 + 12.7, 181.61, 0)
    rl = sym('Device:R', f'RL{n}', '1k', 'R_Axial_P7.62', x0 + 12.7, 163.83,
             refpos=(x0 + 15.24, 162.56, 'left'), valpos=(x0 + 15.24, 165.1, 'left'))
    W(rl['2'], led['A']); lab(f'LA{n}', x0 + 12.7, 169.55, 0)
    W(rl['1'], (x0 + 12.7, 157.48)); pwr('+12V', x0 + 12.7, 157.48)
txt('Q2 copia la tensión media del PWM (filtro R5-C5) en BUS. Cada etapa enciende su LED cuando', 25.4, 222.25, 1.27, False)
txt('BUS supera su umbral (divisor RT / RB). Umbrales para 12 V; para 9 V: RT = 150 Ω, 2,2k, 4,7k, 5,6k, 6,8k.', 25.4, 224.79, 1.27, False)

# agujeros de fijación
txt('FIJACIÓN', 325.12, 142.24)
for k in range(4):
    sym('Mechanical:MountingHole', f'H{k + 1}', 'M3', 'MountingHole_3.2mm_M3', 327.66 + k * 15.24, 154.94,
        refpos=(327.66 + k * 15.24 + 2.54, 153.67, 'left'), valpos=(327.66 + k * 15.24 + 2.54, 156.21, 'left'), ds='')


# =====================================================================================
#  uniones automáticas y escritura
# =====================================================================================
def en_seg(p, a, b):
    (x, y), (x1, y1), (x2, y2) = p, a, b
    if abs((x2 - x1) * (y - y1) - (y2 - y1) * (x - x1)) > 1e-6:
        return False
    return min(x1, x2) - 1e-6 <= x <= max(x1, x2) + 1e-6 and min(y1, y2) - 1e-6 <= y <= max(y1, y2) + 1e-6


# partir cables donde cae un pin o el extremo de otro cable en su interior
def partir(ws, puntos):
    out = []
    for a, b in ws:
        cortes = sorted({p for p in puntos if en_seg(p, a, b) and p != a and p != b},
                        key=lambda p: (p[0] - a[0]) ** 2 + (p[1] - a[1]) ** 2)
        seq = [a] + cortes + [b]
        out += list(zip(seq[:-1], seq[1:]))
    return out


wires = partir(wires, set(pinpts) | set(p for w in wires for p in w))
cands = set(p for w in wires for p in w)
juncs = []
for p in cands:
    n = sum(1 for a, b in wires if en_seg(p, a, b))
    n += sum(1 for q in pinpts if abs(q[0] - p[0]) < 1e-6 and abs(q[1] - p[1]) < 1e-6)
    interior = any(en_seg(p, a, b) and p != a and p != b for a, b in wires)
    if n >= 3 or (interior and n >= 2):
        juncs.append(p)

def con_ids(sy):
    out = [sy[0], sy[1]]
    nid = 4
    for x in sy[2:]:
        if isinstance(x, list) and x and x[0] == 'property':
            i = PID.get(x[1])
            if i is None:
                i = nid; nid += 1
            x = [x[0], x[1], x[2], [Sym('id'), i]] + x[3:]
        out.append(x)
    return out


libsyms = []
for k, s in SYMS.items():
    libsyms.append(con_ids([s[0], k] + s[2:]))

doc = [Sym('kicad_sch'), [Sym('version'), Sym('20211123')], [Sym('generator'), Sym('eeschema')],
       [Sym('uuid'), Sym(ROOT)], [Sym('paper'), 'A3'],
       [Sym('title_block'), [Sym('title'), 'Control PWM de motor DC + indicador de velocidad de 5 LED'],
        [Sym('date'), '2026-11-30'], [Sym('rev'), 'v4'],
        [Sym('company'), 'UCSA 2026 · Nanotecnología y Micromecánica'],
        [Sym('comment'), 1, 'NE555 astable (~1,4 kHz) + IRFZ44N · indicador con 2N2222'],
        [Sym('comment'), 2, 'Placa de 100 × 100 mm, una capa (lado inferior)']],
       [Sym('lib_symbols')] + libsyms]
for p in juncs:
    doc.append([Sym('junction'), [Sym('at'), p[0], p[1]], [Sym('diameter'), 0], [Sym('color'), 0, 0, 0, 0], [Sym('uuid'), Sym(U())]])
for a, b in wires:
    doc.append([Sym('wire'), [Sym('pts'), [Sym('xy'), a[0], a[1]], [Sym('xy'), b[0], b[1]]],
                [Sym('stroke'), [Sym('width'), 0], [Sym('type'), Sym('default')]], [Sym('uuid'), Sym(U())]])
for name, x, y, r in labels:
    doc.append([Sym('label'), name, [Sym('at'), x, y, r], [Sym('fields_autoplaced')],
                [Sym('effects'), [Sym('font'), [Sym('size'), 1.27, 1.27]], [Sym('justify'), Sym('left'), Sym('bottom')]],
                [Sym('uuid'), Sym(U())]])
for t, x, y, size, bold in texts:
    f = [Sym('font'), [Sym('size'), size, size]] + ([Sym('bold')] if bold else [])
    doc.append([Sym('text'), t, [Sym('at'), x, y, 0],
                [Sym('effects'), f, [Sym('justify'), Sym('left'), Sym('bottom')]], [Sym('uuid'), Sym(U())]])
doc += insts
doc.append([Sym('sheet_instances'), [Sym('path'), '/', [Sym('page'), '1']]])
doc.append([Sym('symbol_instances')] + [[Sym('path'), '/' + u, [Sym('reference'), r], [Sym('unit'), 1], [Sym('value'), v],
                                          [Sym('footprint'), f]] for u, r, v, f in sorted(INSTS, key=lambda t: t[1])])
open(f'proyecto/{PROY}.kicad_sch', 'w', encoding='utf-8').write(S.dump(doc) + '\n')
print('ok', len(insts), 'símbolos', len(wires), 'cables', len(juncs), 'uniones')
