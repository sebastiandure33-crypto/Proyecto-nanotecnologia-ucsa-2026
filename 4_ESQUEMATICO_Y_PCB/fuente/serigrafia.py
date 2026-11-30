"""Extrae la serigrafía v4 (PDF vectorial, espejada) -> polígonos en coordenadas de diseño."""
import pickle
import numpy as np
import pymupdf as f
from shapely.geometry import Polygon
from shapely import make_valid

MM = 72 / 25.4
d = f.open(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), '..', '..', '3_PLACA_PCB', 'M4_LED_v4_serigrafia_toner.pdf'))
p = d[0]
X0, Y0 = 15, 30
T = lambda pt: (85 - (pt.x / MM - X0), 95 - (pt.y / MM - Y0))
big, circ = None, []
for x in p.get_drawings():
    r = x['rect']
    if not (14 * MM < r.x0 and r.x1 < 101 * MM and 29 * MM < r.y0 and r.y1 < 126 * MM):
        continue
    if x['type'] == 'f' and len(x['items']) > 50:
        big = x
    elif x['type'] == 's' and abs(x.get('width', 0) - 0.25) < 0.05:
        circ.append(T(f.Point((r.x0 + r.x1) / 2, (r.y0 + r.y1) / 2)))
pads = pickle.load(open('pistas_v4.pkl', 'rb'))['pads']
P = np.array([(q['x'], q['y']) for q in pads])
err = [np.min(np.hypot(P[:, 0] - x, P[:, 1] - y)) for x, y in circ]
print('círculos', len(circ), 'error máx. contra pads', round(max(err), 3))
rings, cur = [], []
for it in big['items']:
    if it[0] == 'l':
        segs = [(it[1], it[2])]
    elif it[0] == 'c':
        # curva bezier: muestreo
        p0, p1, p2, p3 = it[1:5]
        ts = np.linspace(0, 1, 9)
        pts = [f.Point((1 - t) ** 3 * p0.x + 3 * (1 - t) ** 2 * t * p1.x + 3 * (1 - t) * t ** 2 * p2.x + t ** 3 * p3.x,
                       (1 - t) ** 3 * p0.y + 3 * (1 - t) ** 2 * t * p1.y + 3 * (1 - t) * t ** 2 * p2.y + t ** 3 * p3.y) for t in ts]
        segs = list(zip(pts[:-1], pts[1:]))
    else:
        continue
    for a_, b_ in segs:
        a, b = T(a_), T(b_)
        if cur and (abs(cur[-1][0] - a[0]) > 1e-6 or abs(cur[-1][1] - a[1]) > 1e-6):
            rings.append(cur); cur = []
        if not cur:
            cur = [a]
        cur.append(b)
rings.append(cur)
polys = sorted([make_valid(Polygon(r)) for r in rings if len(r) >= 4], key=lambda g: -g.area)
geom = Polygon()
for pg in polys:
    geom = geom.symmetric_difference(pg)
geom = make_valid(geom).buffer(0)
print('anillos', len(rings), 'área', round(geom.area, 1), 'bounds', [round(v, 1) for v in geom.bounds])
pickle.dump(geom, open('serigrafia_v4.pkl', 'wb'))
