"""Lector/escritor mínimo de S-expresiones de KiCad y utilidades para símbolos."""
import re
import math

_tok = re.compile(r'\s*(?:(\()|(\))|("(?:[^"\\]|\\.)*")|([^\s()"]+))')


class Sym(str):
    """átomo sin comillas"""


def parse(text):
    stack, cur = [], []
    pos = 0
    n = len(text)
    while pos < n:
        m = _tok.match(text, pos)
        if not m:
            if text[pos:].strip() == '':
                break
            raise ValueError(text[pos:pos + 50])
        pos = m.end()
        if m.group(1):
            stack.append(cur); cur = []
        elif m.group(2):
            done = cur; cur = stack.pop(); cur.append(done)
        elif m.group(3) is not None:
            cur.append(m.group(3)[1:-1].replace('\\"', '"').replace('\\\\', '\\'))
        else:
            cur.append(Sym(m.group(4)))
    return cur[0] if len(cur) == 1 else cur


def dump(e, ind=0):
    if isinstance(e, list):
        if not e:
            return '()'
        simple = all(not isinstance(x, list) for x in e)
        if simple:
            return '(' + ' '.join(dump(x) for x in e) + ')'
        s = '('
        for i, x in enumerate(e):
            if isinstance(x, list):
                s += '\n' + '  ' * (ind + 1) + dump(x, ind + 1)
            else:
                s += ('' if i == 0 else ' ') + dump(x)
        return s + ')'
    if isinstance(e, Sym):
        return str(e)
    if isinstance(e, bool):
        return 'yes' if e else 'no'
    if isinstance(e, (int, float)):
        v = round(float(e), 4)
        return str(int(v)) if v == int(v) else f'{v:.4f}'.rstrip('0')
    return '"' + str(e).replace('\\', '\\\\').replace('"', '\\"') + '"'


def find(e, key):
    return [x for x in e if isinstance(x, list) and x and x[0] == key]


def lib_symbol(libfile, name):
    lib = parse(open(libfile, encoding='utf-8').read())
    for s in find(lib, 'symbol'):
        if s[1] == name:
            return s
    raise KeyError(name)


def pins(sym):
    """[(numero, nombre, x, y, ang, largo)] en coordenadas del símbolo (y hacia arriba)."""
    out = []

    def walk(e):
        for x in e:
            if isinstance(x, list) and x:
                if x[0] == 'pin':
                    at = find(x, 'at')[0]
                    ln = find(x, 'length')[0][1]
                    nm = find(x, 'name')[0][1]
                    nu = find(x, 'number')[0][1]
                    out.append((nu, nm, float(at[1]), float(at[2]), float(at[3]) if len(at) > 3 else 0.0, float(ln)))
                else:
                    walk(x)
    walk(sym)
    return out


def xform(px, py, x, y, rot, mirror=None):
    """pin del símbolo -> hoja (y hacia abajo). rot en grados (antihorario en el símbolo)."""
    if mirror == 'y':
        px = -px
    a = math.radians(rot)
    rx = px * math.cos(a) - py * math.sin(a)
    ry = px * math.sin(a) + py * math.cos(a)
    return round(x + rx, 3), round(y - ry, 3)
