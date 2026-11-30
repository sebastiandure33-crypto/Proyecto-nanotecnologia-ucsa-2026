"""Definición de la placa M4 + indicador LED. Coordenadas en mm, origen abajo-izquierda, vista desde componentes."""
BW, BH = 80.0, 90.0
MH = [(4, 4), (76, 4), (4, 86), (76, 86)]

# pad: (x, y, net, kind, size, drill, square)
# kind: 'c' círculo (size = diámetro), 'ov' óvalo vertical (size=(w,h))
comps = []

def comp(ref, value, fp, pads, **kw):
    comps.append(dict(ref=ref, value=value, fp=fp, pads=pads, **kw))

def P(x, y, net, size=2.0, drill=0.85, sq=False, kind='c', name=''):
    return dict(x=x, y=y, net=net, size=size, drill=drill, sq=sq, kind=kind, name=name)

# ---------------- circuito original (posiciones del diseño M4) ----------------
comp('J1', 'Bornera 2 vías', 'TB', [P(5.08, 29.60, 'GND', 2.8, 1.3, name='GND'), P(5.08, 24.52, 'VIN', 2.8, 1.3, True, name='+12V')], rot=90)
comp('F1', 'PTC 3 A', 'PTC', [P(11.43, 46.11, 'VF', 2.2, 1.0), P(11.43, 41.03, 'VIN', 2.2, 1.0)])
comp('D1', '1N5822', 'DO201', [P(16.51, 48.65, 'VF', 3.0, 1.4, True, name='K'), P(31.75, 48.65, 'GND', 3.0, 1.4, name='A')])
comp('C1', '470µF 25V', 'CPOL10', [P(20.32, 42.30, 'VF', 2.2, 1.0, True, name='+'), P(20.32, 37.30, 'GND', 2.2, 1.0, name='-')])
comp('C2', '100nF', 'CAP', [P(38.10, 39.76, 'VF', 1.9, 0.8), P(33.02, 39.76, 'GND', 1.9, 0.8)])
u = []
for i, (x, y, net) in enumerate([(33.02, 34.68, 'GND'), (33.02, 32.14, 'TH'), (33.02, 29.60, 'OUT'), (33.02, 27.06, 'VF'),
                                  (40.64, 27.06, 'CV'), (40.64, 29.60, 'TH'), (40.64, 32.14, 'DIS'), (40.64, 34.68, 'VF')]):
    u.append(P(x, y, net, (1.7, 2.3), 0.8, i == 0, kind='oh', name=str(i + 1)))
comp('U1', 'NE555', 'DIP8', u)
comp('C3', '10nF', 'CAP', [P(31.75, 21.98, 'CV', 1.9, 0.8), P(26.67, 21.98, 'GND', 1.9, 0.8)])
comp('C4', '10nF pol.', 'CAP', [P(29.21, 30.87, 'TH', 1.9, 0.8), P(24.13, 30.87, 'GND', 1.9, 0.8)])
comp('R1', '1k', 'AX', [P(46.99, 39.76, 'VF'), P(46.99, 29.60, 'DIS')])
comp('D2', '1N4148', 'DO35', [P(46.99, 25.79, 'DIS', 1.9, 0.8, name='A'), P(46.99, 18.17, 'PA', 1.9, 0.8, True, name='K')])
comp('D3', '1N4148', 'DO35', [P(50.80, 25.79, 'DIS', 1.9, 0.8, True, name='K'), P(50.80, 18.17, 'PB', 1.9, 0.8, name='A')])
comp('RV1', '100k lin', 'POT16', [P(31.91, 16.90, 'PB', 2.6, 1.2, name='1'), P(36.91, 16.90, 'TH', 2.6, 1.2, name='2'), P(41.91, 16.90, 'PA', 2.6, 1.2, name='3')])
comp('R2', '100Ω', 'AX', [P(35.56, 48.65, 'OUT'), P(45.72, 48.65, 'GATE')])
comp('R4', '1k', 'AX', [P(35.56, 44.84, 'OUT'), P(45.72, 44.84, 'LEDA')])
comp('LED1', 'amarillo', 'LED5', [P(53.34, 41.03, 'LEDA', 1.9, 0.8, name='A'), P(55.88, 41.03, 'GND', 1.9, 0.8, True, name='K')])
comp('R3', '10k', 'AX', [P(64.77, 21.98, 'GATE'), P(54.61, 21.98, 'GND')])
comp('Q1', 'IRFZ44N', 'TO220', [P(59.69, 15.63, 'GND', (1.8, 2.8), 1.1, kind='ov', name='S'),
                                P(62.23, 15.63, 'MOTN', (1.8, 2.8), 1.1, kind='ov', name='D'),
                                P(64.77, 15.63, 'GATE', (1.8, 2.8), 1.1, kind='ov', name='G')])
comp('D4', '1N5822', 'DO201', [P(68.58, 41.03, 'VF', 3.0, 1.4, True, name='K'), P(68.58, 25.79, 'MOTN', 3.0, 1.4, name='A')])
comp('J2', 'Bornera 2 vías', 'TB', [P(74.93, 21.98, 'VF', 2.8, 1.3, name='M+'), P(74.93, 16.90, 'MOTN', 2.8, 1.3, True, name='M-')], rot=270)

# ---------------- indicador nuevo ----------------
comp('Q2', '2N2222', 'TO92', [P(10.00, 59.0, 'VF', (1.5, 2.2), 0.8, kind='ov', name='C'),
                              P(12.54, 59.0, 'FILT', (1.5, 2.2), 0.8, kind='ov', name='B'),
                              P(15.08, 59.0, 'BUS', (1.5, 2.2), 0.8, kind='ov', name='E')], flat='up')
comp('R5', '4,7k', 'AX', [P(12.54, 55.0, 'FILT'), P(22.70, 55.0, 'OUT')])
comp('C5', '22µF 25V', 'CPOL5', [P(8.0, 55.0, 'FILT', 1.9, 0.8, True, name='+'), P(8.0, 52.5, 'GND', 1.9, 0.8, name='-')])

RTOP = ['1,2k', '4,7k', '8,2k', '10k', '12k']
LEDC = ['verde', 'verde', 'amarillo', 'amarillo', 'rojo']
X0 = [22.0, 32.5, 43.0, 53.5, 64.0]
for i, x0 in enumerate(X0):
    n = i + 1
    comp(f'RL{n}', '1k', 'AX', [P(x0, 87.3, 'VF'), P(x0, 79.68, f'A{n}')], short=True)
    comp(f'L{n}', LEDC[i], 'LED5', [P(x0 + 3.2, 82.5, f'A{n}', 1.9, 0.8, name='A'), P(x0 + 3.2, 79.96, f'C{n}', 1.9, 0.8, True, name='K')])
    comp(f'Q{n+2}', '2N2222', 'TO92', [P(x0 + 0.66, 74.0, 'GND', (1.5, 2.2), 0.8, kind='ov', name='E'),
                                       P(x0 + 3.20, 74.0, f'B{n}', (1.5, 2.2), 0.8, kind='ov', name='B'),
                                       P(x0 + 5.74, 74.0, f'C{n}', (1.5, 2.2), 0.8, kind='ov', name='C')], flat='down')
    comp(f'RB{n}', '1k', 'AX', [P(x0 + 3.2, 70.0, f'B{n}'), P(x0 + 3.2, 62.38, 'GND')], short=True)
    comp(f'RT{n}', RTOP[i], 'AX', [P(x0 + 8.3, 70.5, f'B{n}'), P(x0 + 8.3, 62.88, 'BUS')], short=True)

WIDTH = {'VIN': 1.6, 'VF': 1.5, 'MOTN': 1.6}
DEFAULT_W = 0.8
ORDER = ['VIN', 'MOTN', 'VF', 'GATE', 'OUT', 'TH', 'DIS', 'PA', 'PB', 'CV', 'LEDA', 'FILT', 'BUS'] + \
        [f'{p}{n}' for n in range(1, 6) for p in ('A', 'C', 'B')]
