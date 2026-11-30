"""Reconstruye las pistas (eje + ancho) de cada isla de cobre de la máscara v4."""
import pickle
import math
import numpy as np
from collections import defaultdict
from shapely.geometry import Point, LineString
from shapely import contains_xy
from skimage.morphology import skeletonize
from scipy import ndimage
import design as D

RES = 0.04
g = pickle.load(open('cobre_v4.pkl', 'rb'))
isl = sorted(g.geoms, key=lambda a: -a.area)

# pads finales (v4): C2 subido 0,85 · base de los TO-92 +2 mm · W1 nuevo
SZ = {'AX': 2.6, 'DO35': 2.6, 'CAP': 2.6, 'PTC': 2.8, 'CPOL10': 2.8, 'TB': 3.8, 'DO201': 3.8, 'POT16': 3.0,
      'TO92': 2.4, 'LED5': 2.6, 'CPOL5': 2.6, 'DIP8': 3.0, 'TO220': 3.2}
pads = []
for c in D.comps:
    for p in c['pads']:
        x, y = p['x'], p['y']
        if c['ref'] == 'C2':
            y += 0.85
        if c['fp'] == 'TO92' and p['name'] == 'B':
            y += 2.0
        pads.append(dict(ref=c['ref'], name=p['name'], net=p['net'], x=round(x, 3), y=round(y, 3), r=SZ[c['fp']] / 2))
pads += [dict(ref='W1', name='1', net='VF', x=28.4, y=39.2, r=1.3), dict(ref='W1', name='2', net='VF', x=38.56, y=39.2, r=1.3)]


def pads_en(a):
    return [p for p in pads if a.buffer(0.02).contains(Point(p['x'], p['y']))]


def esqueleto(a):
    x0, y0, x1, y1 = a.bounds
    x0 -= 0.5; y0 -= 0.5
    nx, ny = int((x1 - x0) / RES) + 14, int((y1 - y0) / RES) + 14
    xs = x0 + (np.arange(nx) + 0.5) * RES
    ys = y0 + (np.arange(ny) + 0.5) * RES
    GX, GY = np.meshgrid(xs, ys, indexing='ij')
    m = contains_xy(a, GX, GY)
    dt = ndimage.distance_transform_edt(m) * RES
    sk = skeletonize(m)
    return sk, dt, xs, ys


def grafo(sk):
    pts = set(zip(*np.nonzero(sk)))
    vec = {}
    for (i, j) in pts:
        vec[(i, j)] = [(i + di, j + dj) for di in (-1, 0, 1) for dj in (-1, 0, 1)
                       if (di or dj) and (i + di, j + dj) in pts]
    nodos = {p for p, v in vec.items() if len(v) != 2}
    aristas, vistos = [], set()
    for n in nodos:
        for v in vec[n]:
            if (n, v) in vistos:
                continue
            cam = [n, v]
            prev, cur = n, v
            while cur not in nodos:
                nxt = [w for w in vec[cur] if w != prev]
                if not nxt:
                    break
                prev, cur = cur, nxt[0]
                cam.append(cur)
            vistos.add((cam[-1], cam[-2])); vistos.add((n, v))
            aristas.append(cam)
    return aristas


tracks = []
informe = []
for k, a in enumerate(isl):
    ps = pads_en(a)
    nets = {p['net'] for p in ps}
    if not ps or nets == {'GND'}:
        continue
    net = nets.pop()
    sk, dt, xs, ys = esqueleto(a)
    aristas = grafo(sk)
    segs = []
    for cam in aristas:
        P = [(xs[i], ys[j]) for i, j in cam]
        w = [dt[i, j] for i, j in cam]
        L = LineString(P)
        segs.append((L, float(np.median(w)) * 2))

    def pad_de(pt):
        for p in ps:
            if math.hypot(pt[0] - p['x'], pt[1] - p['y']) < p['r'] + 0.05:
                return p
        return None

    # quitar tramos dentro de pads y ramitas sueltas; ajustar extremos al centro del pad
    limpio = []
    for L, w in segs:
        c = list(L.coords)
        pa, pb = pad_de(c[0]), pad_de(c[-1])
        dentro = all(pad_de(q) is not None for q in c[::3])
        if dentro:
            continue
        if (pa is None or pb is None) and L.length < 1.6:
            # ramita: un extremo libre y corta
            libre = [q for q, pp in ((c[0], pa), (c[-1], pb)) if pp is None]
            if len(libre) == 1:
                continue
        # recortar la parte dentro de los pads y llevar el extremo al centro
        if pa is not None:
            while len(c) > 2 and pad_de(c[1]) is pa:
                c.pop(0)
            c[0] = (pa['x'], pa['y'])
        if pb is not None:
            while len(c) > 2 and pad_de(c[-2]) is pb:
                c.pop()
            c[-1] = (pb['x'], pb['y'])
        limpio.append((LineString(c), w))
    # simplificar y redondear ancho
    for L, w in limpio:
        s = L.simplify(0.12)
        wq = max(0.8, round(w / 0.1) * 0.1)
        cs = list(s.coords)
        for (xa, ya), (xb, yb) in zip(cs[:-1], cs[1:]):
            if math.hypot(xb - xa, yb - ya) > 0.05:
                tracks.append(dict(net=net, x1=xa, y1=ya, x2=xb, y2=yb, w=wq))
    # control: lo reconstruido cubre la isla
    from shapely.ops import unary_union
    rec = unary_union([LineString([(t['x1'], t['y1']), (t['x2'], t['y2'])]).buffer(t['w'] / 2, 16)
                       for t in tracks if t['net'] == net] +
                      [Point(p['x'], p['y']).buffer(p['r'], 32) for p in ps])
    falta = a.difference(rec.buffer(0.15)).area
    sobra = rec.difference(a.buffer(0.15)).area
    informe.append((k, net, len(ps), round(falta, 2), round(sobra, 2)))
for r in informe:
    print(r)
print(len(tracks), 'segmentos')
pickle.dump(dict(tracks=tracks, pads=pads), open('pistas_v4.pkl', 'wb'))
