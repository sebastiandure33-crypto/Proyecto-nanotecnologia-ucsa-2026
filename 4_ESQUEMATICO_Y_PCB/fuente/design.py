"""Placa M4 + indicador v3: 85x95 mm, pads y pistas más grandes. Generada a partir del diseño 80x90."""
import copy
import design_old as O

BW, BH = 85.0, 95.0
MH = [(4, 4), (81, 4), (4, 91), (81, 91)]
TEXT = 'UCSA 2026'
TEXT_BOX = (9.5, 1.7, 29.5, 6.6)
HS_ZONE = (58.4, 75.4, 1.7, 11.0)
TITLE_POS = (60.0, 57.5)

SX, SY = 1.0625, 1.05
X0_OLD = O.X0
X0 = [23.0, 34.5, 46.0, 57.5, 69.0]


def pad_size(p):
    d = p['drill']
    if p['kind'] == 'oh':                     # DIP
        return (2.7, 1.8), 0.8
    if p['kind'] == 'ov':
        if d >= 1.1:                          # TO-220
            return (2.0, 3.0), 1.1
        return (1.6, 2.4), 0.8                # TO-92
    if d >= 1.3:                              # borneras y 1N5822
        return 3.6, 1.5
    if d >= 1.2:                              # potenciómetro
        return 2.9, 1.2
    if d >= 1.0:
        return 2.6, 1.0
    if d >= 0.85:                             # resistencias
        return 2.4, 0.85
    return 2.2, 0.8


comps = []
for c in O.comps:
    c = copy.deepcopy(c)
    pd = c['pads']
    cx = sum(p['x'] for p in pd) / len(pd); cy = sum(p['y'] for p in pd) / len(pd)
    ref = c['ref']
    if ref in ('Q2', 'R5', 'C5'):
        dx, dy = 1.0, 2.0
    elif ref[:2] in ('RL', 'RB', 'RT') or (ref.startswith('L') and ref[1:].isdigit()) or (ref.startswith('Q') and ref[1:].isdigit() and int(ref[1:]) >= 3):
        n = int(ref[-1]) if ref[0] != 'Q' else int(ref[1:]) - 2
        dx, dy = X0[n - 1] - X0_OLD[n - 1], 2.0
    else:
        dx, dy = cx * SX - cx, cy * SY - cy
    for p in pd:
        p['x'] = round(p['x'] + dx, 3); p['y'] = round(p['y'] + dy, 3)
        size, drill = pad_size(p)
        if c['fp'] == 'LED5':
            size = 2.0
        p['size'], p['drill'] = size, drill
    comps.append(c)

WIDTH = {'VIN': 2.0, 'VF': 2.0, 'MOTN': 2.0, 'GND': 1.2}
DEFAULT_W = 1.0
ORDER = ['TH', 'CV', 'DIS', 'PA', 'PB', 'OUT', 'LEDA', 'GATE', 'FILT', 'BUS'] + \
        [f'{p}{n}' for n in range(1, 6) for p in ('A', 'C', 'B')] + ['VIN', 'MOTN', 'VF']
