"""Convierte la placa de KiCad 7 (20221018) al formato de KiCad 6 (20211014), que es el que importa CircuitMaker."""
import sys
import sexp as S
from sexp import Sym

GRAF = {'fp_line', 'fp_circle', 'fp_arc', 'fp_poly', 'fp_rect', 'gr_line', 'gr_poly', 'gr_rect', 'gr_circle', 'gr_arc'}


def conv(e):
    if not isinstance(e, list):
        return e
    if e and e[0] == 'setup':
        return [x for x in e if not (isinstance(x, list) and x and x[0] == 'pcbplotparams')]
    out = []
    for x in e:
        if isinstance(x, list) and x:
            if x[0] == 'thermal_bridge_angle':
                continue
            if x[0] == 'island':
                continue
            if x[0] == 'stroke' and e[0] in GRAF:
                w = S.find(x, 'width')[0][1]
                out.append([Sym('width'), w])
                continue
            out.append(conv(x))
        else:
            out.append(x)
    if e and e[0] == 'kicad_pcb':
        for i, x in enumerate(out):
            if isinstance(x, list) and x and x[0] == 'version':
                out[i] = [Sym('version'), Sym('20211014')]
    return out


src, dst = sys.argv[1], sys.argv[2]
d = S.parse(open(src, encoding='utf-8').read())
open(dst, 'w', encoding='utf-8').write(S.dump(conv(d)) + '\n')
print('ok', dst)
