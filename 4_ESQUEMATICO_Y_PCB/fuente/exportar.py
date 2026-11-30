"""Arma la carpeta de entrega (KiCad 6 para importar en CircuitMaker + PDF + Gerber + BOM + imágenes) y el .zip."""
import os
import shutil
import subprocess
import pickle
import csv
import zipfile
from collections import OrderedDict
import pymupdf as fz
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
import sexp as S

AQUI = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(AQUI, 'proyecto')
NOM = 'PWM_Motor_LED'
ENT = os.path.join(AQUI, 'entrega', NOM)
shutil.rmtree(os.path.join(AQUI, 'entrega'), ignore_errors=True)
for d in ('KiCad', 'PDF', 'Gerber', 'Imagenes'):
    os.makedirs(os.path.join(ENT, d), exist_ok=True)
K = os.path.join(ENT, 'KiCad')


def run(*a):
    r = subprocess.run(list(a), capture_output=True, text=True)
    if r.returncode:
        raise SystemExit(' '.join(a) + '\n' + r.stdout + r.stderr)


# ---------------------------------------------------------------- proyecto KiCad 6
shutil.copy(os.path.join(SRC, NOM + '.kicad_sch'), K)
run('python3', os.path.join(AQUI, 'a_kicad6.py'), os.path.join(SRC, NOM + '.kicad_pcb'), os.path.join(K, NOM + '.kicad_pcb'))
shutil.copy(os.path.join(SRC, NOM + '.kicad_pro'), K)
shutil.copy(os.path.join(SRC, 'fp-lib-table'), K)
os.makedirs(os.path.join(K, 'UCSA_PWM.pretty'))
for f in sorted(os.listdir(os.path.join(SRC, 'UCSA_PWM.pretty'))):
    d = S.parse(open(os.path.join(SRC, 'UCSA_PWM.pretty', f), encoding='utf-8').read())
    import importlib.util
    spec = importlib.util.spec_from_file_location('a6', os.path.join(AQUI, 'a_kicad6.py'))
    txt = open(os.path.join(SRC, 'UCSA_PWM.pretty', f), encoding='utf-8').read()
    txt = txt.replace('(version 20221018)', '(version 20211014)')
    d = S.parse(txt)

    def conv(e):
        if not isinstance(e, list):
            return e
        out = []
        for x in e:
            if isinstance(x, list) and x:
                if x[0] == 'thermal_bridge_angle':
                    continue
                if x[0] == 'stroke' and str(e[0]).startswith('fp_'):
                    out.append([S.Sym('width'), S.find(x, 'width')[0][1]]); continue
                out.append(conv(x))
            else:
                out.append(x)
        return out
    open(os.path.join(K, 'UCSA_PWM.pretty', f), 'w', encoding='utf-8').write(S.dump(conv(d)) + '\n')

sch = os.path.join(K, NOM + '.kicad_sch')
pcb = os.path.join(K, NOM + '.kicad_pcb')

# ---------------------------------------------------------------- PDF
run('kicad-cli', 'sch', 'export', 'pdf', '-o', os.path.join(ENT, 'PDF', '01_Esquematico.pdf'), sch)
run('kicad-cli', 'pcb', 'export', 'pdf', '-l', 'B.Cu,Edge.Cuts', '--black-and-white', '-o',
    os.path.join(ENT, 'PDF', '02_PCB_cobre_inferior_1a1.pdf'), pcb)
run('kicad-cli', 'pcb', 'export', 'pdf', '-l', 'F.SilkS,Edge.Cuts', '--black-and-white', '-o',
    os.path.join(ENT, 'PDF', '03_PCB_serigrafia_1a1.pdf'), pcb)
run('kicad-cli', 'pcb', 'export', 'pdf', '-l', 'B.Cu,F.SilkS,F.Fab,Edge.Cuts', '-o',
    os.path.join(ENT, 'PDF', '04_PCB_ensamble.pdf'), pcb)

# ---------------------------------------------------------------- Gerber + taladrado
G = os.path.join(ENT, 'Gerber')
run('kicad-cli', 'pcb', 'export', 'gerbers', '-l', 'F.Cu,B.Cu,F.SilkS,F.Mask,B.Mask,Edge.Cuts', '-o', G + os.sep, pcb)
run('kicad-cli', 'pcb', 'export', 'drill', '--format', 'excellon', '--excellon-separate-th', '-o', G + os.sep, pcb)

# ---------------------------------------------------------------- lista de materiales
DESC = {'R': 'Resistencia 1/4 W', 'C': 'Capacitor', 'D': 'Diodo', 'L': 'LED 5 mm', 'Q': 'Transistor', 'U': 'Circuito integrado',
        'J': 'Bornera 2 vías paso 5,08', 'F': 'Fusible', 'W': 'Puente de alambre', 'H': 'Agujero de fijación M3'}
d = S.parse(open(sch, encoding='utf-8').read())
filas = []
for s in S.find(d, 'symbol'):
    pr = {p[1]: p[2] for p in S.find(s, 'property')}
    ref = pr['Reference']
    if ref.startswith('#'):
        continue
    import re
    pref = re.match(r'[A-Z]+', ref).group(0)
    filas.append((ref, pr['Value'], pr['Footprint'].split(':')[-1]))
grp = OrderedDict()
orden = lambda r: (re.match(r'[A-Z]+', r).group(0), int(re.search(r'\d+', r).group(0)))
for ref, val, fp in sorted(filas, key=lambda t: orden(t[0])):
    grp.setdefault((val, fp, re.match(r'[A-Z]+', ref).group(0)), []).append(ref)
with open(os.path.join(ENT, 'Lista_de_materiales.csv'), 'w', newline='', encoding='utf-8-sig') as fh:
    w = csv.writer(fh, delimiter=';')
    w.writerow(['Cant.', 'Referencias', 'Valor', 'Huella', 'Descripción'])
    for (val, fp, pref), refs in grp.items():
        de = DESC.get(pref[0], '')
        de = {'RV': 'Potenciómetro 16 mm lineal', 'LED': 'LED 5 mm (muestra el PWM)'}.get(pref, de)
        de = {'470µF 25V': 'Capacitor electrolítico', '22µF 25V': 'Capacitor electrolítico', '100nF': 'Capacitor cerámico',
              '10nF': 'Capacitor cerámico', '10nF poliéster': 'Capacitor de poliéster', '1N5822': 'Diodo Schottky 3 A',
              '1N4148': 'Diodo de señal', 'IRFZ44N': 'MOSFET canal N (TO-220)', '2N2222': 'Transistor NPN (TO-92)',
              'NE555': 'Temporizador NE555 (con zócalo DIP-8)'}.get(val, de)
        w.writerow([len(refs), ', '.join(refs), val, fp, de])

# ---------------------------------------------------------------- imágenes
I = os.path.join(ENT, 'Imagenes')
doc = fz.open(os.path.join(ENT, 'PDF', '01_Esquematico.pdf'))
doc[0].get_pixmap(dpi=200).save(os.path.join(I, 'esquematico.png'))
cob = pickle.load(open(os.path.join(AQUI, 'cobre_v4.pkl'), 'rb'))
sil = pickle.load(open(os.path.join(AQUI, 'serigrafia_v4.pkl'), 'rb'))
pads = pickle.load(open(os.path.join(AQUI, 'pistas_v4.pkl'), 'rb'))['pads']
MH = [(4, 4), (81, 4), (4, 91), (81, 91)]


def poly(ax, g, fc, mirror=False, z=2, alpha=1.0):
    for a in getattr(g, 'geoms', [g]):
        if a.area < 0.5 and fc == '#c47a3c':
            pass
        xs, ys = a.exterior.xy
        xs = [85 - x for x in xs] if mirror else list(xs)
        ax.fill(xs, ys, fc=fc, ec='none', zorder=z, alpha=alpha)
        for h in a.interiors:
            xs, ys = h.xy
            xs = [85 - x for x in xs] if mirror else list(xs)
            ax.fill(xs, ys, fc=ax.get_facecolor() if False else '#e9dcb2', ec='none', zorder=z, alpha=alpha)


def lamina(nombre, mirror, capa):
    fig = plt.figure(figsize=(6, 6))
    ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(-8.5, 93.5); ax.set_ylim(-3.5, 98.5); ax.set_aspect('equal'); ax.axis('off')
    ax.add_patch(Rectangle((-7.5, -2.5), 100, 100, fc='#e9dcb2', ec='#8c7a4f', lw=1.2, zorder=1))
    if capa == 'cobre':
        poly(ax, cob, '#c47a3c', mirror, z=2)
    else:
        poly(ax, cob, '#d9b98a', mirror, z=2, alpha=0.55)
        poly(ax, sil, '#1d1d1d', mirror, z=4)
    for p in pads:
        x = 85 - p['x'] if mirror else p['x']
        ax.add_patch(plt.Circle((x, p['y']), 0.5, fc='white', ec='none', zorder=5))
    for x, y in MH:
        x = 85 - x if mirror else x
        ax.add_patch(plt.Circle((x, y), 1.6, fc='white', ec='#8c7a4f', lw=0.6, zorder=5))
    fig.savefig(os.path.join(I, nombre), dpi=250, facecolor='white')
    plt.close(fig)


lamina('pcb_cobre_lado_inferior.png', True, 'cobre')
lamina('pcb_lado_componentes.png', False, 'silk')

# ---------------------------------------------------------------- LEEME
open(os.path.join(ENT, 'LEEME.txt'), 'w', encoding='utf-8').write(open(os.path.join(AQUI, 'LEEME_ENTREGA.txt'), encoding='utf-8').read())

# ---------------------------------------------------------------- zip
zp = os.path.join(AQUI, 'entrega', NOM + '.zip')
with zipfile.ZipFile(zp, 'w', zipfile.ZIP_DEFLATED) as z:
    for raiz, _, fs in os.walk(ENT):
        for f in sorted(fs):
            p = os.path.join(raiz, f)
            z.write(p, os.path.relpath(p, os.path.dirname(ENT)))
print('zip', zp, round(os.path.getsize(zp) / 1e6, 2), 'MB')
for raiz, _, fs in os.walk(ENT):
    for f in sorted(fs):
        print('  ', os.path.relpath(os.path.join(raiz, f), ENT))
