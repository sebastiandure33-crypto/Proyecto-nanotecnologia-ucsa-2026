"""Compara la conectividad del esquemático (netlist de kicad-cli) con la de la placa v4."""
import sys
import sexp as S
import pickle
from collections import defaultdict

REN = {'VF': '+12V', 'MOTN': 'MOTOR-'}
for n in range(1, 6):
    REN[f'A{n}'] = f'LA{n}'; REN[f'B{n}'] = f'QB{n}'; REN[f'C{n}'] = f'LK{n}'


def red_esquema(path):
    d = S.parse(open(path, encoding='utf-8').read())
    nets = S.find(d, 'nets')[0]
    out = {}
    for n in S.find(nets, 'net'):
        name = S.find(n, 'name')[0][1].lstrip('/')
        out[name] = {(S.find(x, 'ref')[0][1], S.find(x, 'pin')[0][1]) for x in S.find(n, 'node')}
    return out


def red_placa():
    pads = pickle.load(open('pistas_v4.pkl', 'rb'))['pads']
    por = defaultdict(list)
    for p in pads:
        por[p['ref']].append(REN.get(p['net'], p['net']))
    return por


if __name__ == '__main__':
    esq = red_esquema(sys.argv[1] if len(sys.argv) > 1 else 'proyecto/red.net')
    comp = defaultdict(list)
    for net, nodes in esq.items():
        for r, pin in nodes:
            comp[r].append(net)
    pl = red_placa()
    errores = 0
    for r in sorted(set(comp) | set(pl)):
        a, b = sorted(comp.get(r, [])), sorted(pl.get(r, []))
        if a != b:
            errores += 1
            print('DIFERENCIA', r, 'esquema', a, 'placa', b)
    print('componentes', len(pl), 'redes esquema', len(esq), 'diferencias', errores)
    print(sorted(n for n in esq if n.startswith('Net-') or n.startswith('unconnected')))
