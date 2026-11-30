"""Extrae el cobre de la máscara v4 (PDF vectorial) -> shapely, en coordenadas de diseño (85 x 95, origen abajo-izq)."""
import pickle
import numpy as np
import pymupdf as f
from shapely.geometry import Polygon, MultiPolygon
from shapely.ops import unary_union
from shapely import make_valid

MM = 72 / 25.4
d = f.open(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), '..', '..', '3_PLACA_PCB', 'M4_LED_v4_mascara_cobre.pdf'))
p = d[0]
big = None
for x in p.get_drawings():
    r = x['rect']
    if x['type'] == 'f' and len(x['items']) > 1000 and 14 * MM < r.x0 < 30 * MM and 26 * MM < r.y0 < 40 * MM:
        big = x
print('even_odd', big.get('even_odd'), 'items', len(big['items']), big['rect'])
T = lambda pt: (pt.x / MM - 15, 95 - (pt.y / MM - 27))
rings, cur = [], []
for it in big['items']:
    assert it[0] == 'l'
    a, b = T(it[1]), T(it[2])
    if cur and (abs(cur[-1][0] - a[0]) > 1e-6 or abs(cur[-1][1] - a[1]) > 1e-6):
        rings.append(cur); cur = []
    if not cur:
        cur = [a]
    cur.append(b)
rings.append(cur)
print('rings', len(rings))
geom = Polygon()
polys = []
for r in rings:
    if len(r) >= 4:
        pg = make_valid(Polygon(r))
        polys.append(pg)
# even-odd: XOR accumulation, ordenado por área decreciente
polys.sort(key=lambda g: -g.area)
for pg in polys:
    geom = geom.symmetric_difference(pg)
geom = make_valid(geom).buffer(0)
print('area', round(geom.area, 1), 'bounds', [round(v, 2) for v in geom.bounds], 'geoms', len(getattr(geom, 'geoms', [geom])))
pickle.dump(geom, open('cobre_v4.pkl', 'wb'))
