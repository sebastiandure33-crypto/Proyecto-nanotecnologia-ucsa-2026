"""Arma la placa de KiCad 7 (PWM_Motor_LED.kicad_pcb) con las posiciones y las pistas reales de la v4."""
import math
import pickle
import uuid
from collections import defaultdict
import pcbnew
import sexp as S
import design as D
from verificar_red import REN

PROY = 'proyecto/PWM_Motor_LED'
mm = pcbnew.FromMM
OX, OY = 50.0, 50.0                         # esquina sup. izq. de la placa de 100 x 100 en la hoja
OFF = (7.5, 2.5)                            # circuito 85 x 95 centrado en la placa


def K(x, y):
    """coordenadas de diseño (85 x 95, y hacia arriba) -> KiCad (mm, y hacia abajo)"""
    return pcbnew.VECTOR2I(mm(OX + OFF[0] + x), mm(OY + 100 - (OFF[1] + y)))


def KP(px, py):
    """coordenadas de la placa de 100 x 100"""
    return pcbnew.VECTOR2I(mm(OX + px), mm(OY + 100 - py))


# ---------------------------------------------------------------- datos
dat = pickle.load(open('pistas_v4.pkl', 'rb'))
pads = dat['pads']
esq = {}
d = S.parse(open('proyecto/red.net', encoding='utf-8').read())
for n in S.find(S.find(d, 'nets')[0], 'net'):
    name = S.find(n, 'name')[0][1].lstrip('/')
    for x in S.find(n, 'node'):
        esq[(S.find(x, 'ref')[0][1], S.find(x, 'pin')[0][1])] = name
# uuid de cada símbolo (para enlazar huella <-> símbolo)
sch = S.parse(open(PROY + '.kicad_sch', encoding='utf-8').read())
SUUID, VAL, FPN = {}, {}, {}
for s in S.find(sch, 'symbol'):
    props = {p[1]: p[2] for p in S.find(s, 'property')}
    if props['Reference'].startswith('#'):
        continue
    SUUID[props['Reference']] = str(S.find(s, 'uuid')[0][1])
    VAL[props['Reference']] = props['Value']
    FPN[props['Reference']] = props['Footprint'].split(':')[-1]

FPTYPE = {c['ref']: c['fp'] for c in D.comps}
FPTYPE['W1'] = 'JUMPER'
SQ = {(c['ref'], p['name'], round(p['x'], 2)): p['sq'] for c in D.comps for p in c['pads']}

board = pcbnew.BOARD()
ds = board.GetDesignSettings()
ds.m_TrackMinWidth = mm(0.8)
ds.SetCopperLayerCount(2)
board.SetCopperLayerCount(2)
NETS = {}


def net(name):
    if name not in NETS:
        ni = pcbnew.NETINFO_ITEM(board, name)
        board.Add(ni)
        NETS[name] = ni
    return NETS[name]


# ---------------------------------------------------------------- contorno y textos
def linea(layer, a, b, w=0.15, parent=None):
    if parent is None:
        s = pcbnew.PCB_SHAPE(board, pcbnew.SHAPE_T_SEGMENT)
    else:
        s = pcbnew.FP_SHAPE(parent, pcbnew.SHAPE_T_SEGMENT)
    s.SetStart(a); s.SetEnd(b)
    s.SetLayer(layer); s.SetWidth(mm(w))
    if parent is None:
        board.Add(s)
    else:
        s.SetLocalCoord(); parent.Add(s)
    return s


def rect(layer, x0, y0, x1, y1, w=0.15, parent=None, f=K):
    pts = [f(x0, y0), f(x1, y0), f(x1, y1), f(x0, y1)]
    for i in range(4):
        linea(layer, pts[i], pts[(i + 1) % 4], w, parent)


def circ(layer, x, y, r, w=0.15, parent=None, f=K):
    if parent is None:
        s = pcbnew.PCB_SHAPE(board, pcbnew.SHAPE_T_CIRCLE)
    else:
        s = pcbnew.FP_SHAPE(parent, pcbnew.SHAPE_T_CIRCLE)
    s.SetCenter(f(x, y)); s.SetEnd(f(x + r, y))
    s.SetLayer(layer); s.SetWidth(mm(w))
    if parent is None:
        board.Add(s)
    else:
        s.SetLocalCoord(); parent.Add(s)


def arco(layer, x, y, r, a0, a1, w=0.15, parent=None):
    s = pcbnew.FP_SHAPE(parent, pcbnew.SHAPE_T_ARC)
    s.SetCenter(K(x, y))
    s.SetStart(K(x + r * math.cos(math.radians(a0)), y + r * math.sin(math.radians(a0))))
    s.SetArcAngleAndEnd(pcbnew.EDA_ANGLE(-(a1 - a0), pcbnew.DEGREES_T), True)
    s.SetLayer(layer); s.SetWidth(mm(w))
    s.SetLocalCoord(); parent.Add(s)


rect(pcbnew.Edge_Cuts, 0, 0, 100, 100, 0.1, f=KP)


def texto(t, pos, layer, h=1.5, mirror=False, knockout=False, bold=False):
    tx = pcbnew.PCB_TEXT(board)
    tx.SetText(t); tx.SetPosition(pos); tx.SetLayer(layer)
    tx.SetTextSize(pcbnew.VECTOR2I(mm(h), mm(h))); tx.SetTextThickness(mm(h * 0.17 if bold else h * 0.13))
    tx.SetMirrored(mirror)
    if knockout:
        tx.SetIsKnockout(True)
    board.Add(tx)
    return tx


texto('UCSA 2026', K(19.5, 4.15), pcbnew.B_Cu, 3.2, mirror=True, bold=True)
# recuadro sin plano de masa alrededor del texto de cobre (como en la máscara v4)
_ka = pcbnew.ZONE(board)
_ka.SetIsRuleArea(True); _ka.SetDoNotAllowCopperPour(True); _ka.SetDoNotAllowTracks(False)
_ka.SetDoNotAllowVias(False); _ka.SetDoNotAllowPads(False); _ka.SetDoNotAllowFootprints(False)
_ka.SetLayer(pcbnew.B_Cu); _ka.SetZoneName('texto UCSA 2026')
_o = _ka.Outline(); _o.NewOutline()
for _x, _y in [(9.5, 1.7), (29.5, 1.7), (29.5, 6.6), (9.5, 6.6)]:
    _o.Append(K(_x, _y))
board.Add(_ka)
# serigrafía v4 (la que se transfirió a la placa real), como polígonos rellenos
_sg = pickle.load(open('serigrafia_v4.pkl', 'rb'))
from shapely.geometry import Point as _Pt
from shapely.ops import unary_union as _uu
_sg = _sg.difference(_uu([_Pt(q['x'], q['y']).buffer(q['r'] + 0.4, 24) for q in pads])).buffer(0)
_sg = _sg.difference(_uu([_Pt(x - 7.5, y - 2.5).buffer(1.75, 24) for x, y in [(11.5, 6.5), (88.5, 6.5), (11.5, 93.5), (88.5, 93.5)]]))
for _pg in getattr(_sg, 'geoms', [_sg]):
    _sh = pcbnew.PCB_SHAPE(board, pcbnew.SHAPE_T_POLY)
    _ps = pcbnew.SHAPE_POLY_SET(); _ps.NewOutline()
    for _x, _y in list(_pg.exterior.coords)[:-1]:
        _ps.Append(K(_x, _y))
    for _h in _pg.interiors:
        _ps.NewHole()
        for _x, _y in list(_h.coords)[:-1]:
            _ps.Append(K(_x, _y), 0, _ps.HoleCount(0) - 1)
    _sh.SetPolyShape(_ps); _sh.SetFilled(True); _sh.SetWidth(0); _sh.SetLayer(pcbnew.F_SilkS)
    board.Add(_sh)

# ---------------------------------------------------------------- huellas
F_SILK, F_FAB, F_CRT = pcbnew.F_SilkS, pcbnew.F_Fab, pcbnew.F_CrtYd
ESP = {'AX': 2.6, 'DO35': 2.6, 'CAP': 2.6, 'PTC': 2.8, 'CPOL10': 2.8, 'TB': 3.8, 'DO201': 3.8, 'POT16': 3.0,
       'TO92': 2.4, 'JUMPER': 2.6}
porref = defaultdict(list)
for p in pads:
    porref[p['ref']].append(p)


def asignar_pines(ref, ps):
    """número de pin del esquemático para cada pad de la placa (por red; U1 por nombre)."""
    libres = defaultdict(list)
    for (r, pin), n in esq.items():
        if r == ref:
            libres[n].append(pin)
    for n in libres:
        libres[n].sort(key=lambda v: int(v) if v.isdigit() else v)
    out = []
    for p in ps:
        n = REN.get(p['net'], p['net'])
        if ref == 'U1':
            pin = p['name']; libres[n].remove(pin)
        else:
            pin = libres[n].pop(0)
        out.append(pin)
    return out


def scr(x, y):
    """diseño -> pantalla de KiCad (mm, y hacia abajo)"""
    return OX + OFF[0] + x, OY + 100 - (OFF[1] + y)


def silk_local(tipo, ref, loc, pinpos):
    """Contorno en el marco propio de la huella (mm, y hacia abajo). loc: {pin: (x, y)}"""
    seg, cir = [], []
    xs = [v[0] for v in loc.values()]; ys = [v[1] for v in loc.values()]
    R = lambda x0, y0, x1, y1: seg.extend([((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))])
    if tipo in ('AX', 'DO35', 'DO201', 'CAP', 'PTC', 'JUMPER'):
        L = max(xs) - min(xs)
        bl, bw = {'AX': (min(6.3, L - 3.0), 2.5), 'DO35': (min(4.0, L - 3.0), 1.9), 'DO201': (9.5, 5.3),
                  'CAP': (5.0, 2.6), 'PTC': (8.6, 4.2), 'JUMPER': (0, 0)}[tipo]
        if bl:
            R(-bl / 2, -bw / 2, bl / 2, bw / 2)
            if tipo in ('AX', 'DO35', 'DO201') and L / 2 - 1.6 > bl / 2:
                seg.append(((-L / 2 + 1.6, 0), (-bl / 2, 0))); seg.append(((bl / 2, 0), (L / 2 - 1.6, 0)))
        else:
            seg.append(((-L / 2 + 1.6, 0), (L / 2 - 1.6, 0)))
        if tipo in ('DO35', 'DO201'):                      # franja del cátodo (pin 1)
            x = -bl / 2 + 0.7
            seg.append(((x, -bw / 2), (x, bw / 2)))
        return seg, cir, (0, -max(bw / 2, 1.4) - 1.0)
    if tipo in ('CPOL10', 'CPOL5', 'LED5'):
        r = {'CPOL10': 5.2, 'CPOL5': 2.75, 'LED5': 2.9}[tipo]
        cir.append(((0, 0), r))
        if tipo == 'LED5':                                  # lado plano = cátodo (pin 1)
            seg.append(((-2.45, -1.55), (-2.45, 1.55)))
        else:                                               # signo + junto al pin 1
            x1 = loc['1'][0]
            seg.append(((x1 - 0.5, -r + 0.9 if tipo == 'CPOL10' else -r - 0.6), (x1 + 0.5, -r + 0.9 if tipo == 'CPOL10' else -r - 0.6)))
            yy = -r + 0.9 if tipo == 'CPOL10' else -r - 0.6
            seg.append(((x1, yy - 0.5), (x1, yy + 0.5)))
        return seg, cir, (0, -r - 1.3)
    if tipo == 'TB':
        R(-5.1, -3.8, 5.1, 3.8)
        return seg, cir, (0, -4.9)
    if tipo == 'TO92':
        yb = [v[1] for k, v in loc.items() if k == '2'][0]
        lado = 1.9 if yb < 0 else -1.9                      # lado plano: opuesto a la base
        seg.append(((-3.4, lado), (3.4, lado)))
        return seg, cir, (0, lado + (1.4 if lado > 0 else -1.4))
    if tipo == 'TO220':
        y0 = ys[0]
        R(min(xs) - 2.7, y0 - 2.4, max(xs) + 2.7, y0 + 3.4)
        seg.append(((min(xs) - 2.7, y0 + 2.1), (max(xs) + 2.7, y0 + 2.1)))
        return seg, cir, (sum(xs) / 3, y0 - 3.6)
    if tipo == 'POT16':                                     # acostado: cuerpo detrás de los pines, eje al frente
        y0 = ys[0]
        R(-8.2, y0 - 10.4, 8.2, y0 - 1.9)
        R(-3.0, y0 + 2.0, 3.0, y0 + 16.4)
        return seg, cir, (9.8, y0 - 6.0)
    if tipo == 'DIP8':
        x0, x1 = min(xs) + 1.6, max(xs) - 1.6
        y0, y1 = min(ys) - 1.4, max(ys) + 1.4
        R(x0, y0, x1, y1)
        cx = (x0 + x1) / 2
        seg.append(((cx - 1.0, y0), (cx, y0 + 1.0))); seg.append(((cx, y0 + 1.0), (cx + 1.0, y0)))
        return seg, cir, (cx, y0 - 1.3)
    return seg, cir, (0, -2)


def forma_pad(tipo, sq):
    if tipo == 'DIP8':
        return (pcbnew.PAD_SHAPE_RECT if sq else pcbnew.PAD_SHAPE_OVAL), (3.0, 1.9)
    if tipo == 'TO220':
        return (pcbnew.PAD_SHAPE_RECT if sq else pcbnew.PAD_SHAPE_OVAL), (2.0, 3.2)
    if tipo in ('LED5', 'CPOL5'):
        return (pcbnew.PAD_SHAPE_RECT if sq else pcbnew.PAD_SHAPE_OVAL), (1.8, 2.6)
    s = ESP[tipo]
    return (pcbnew.PAD_SHAPE_RECT if sq else pcbnew.PAD_SHAPE_CIRCLE), (s, s)


ROTA = {'AX', 'DO35', 'DO201', 'CAP', 'PTC', 'JUMPER', 'CPOL10', 'CPOL5', 'LED5', 'TB', 'TO92'}
HUELLAS = {}
for ref, ps in porref.items():
    tipo = FPTYPE[ref]
    pins = asignar_pines(ref, ps)
    A = {pin: scr(p['x'], p['y']) for p, pin in zip(ps, pins)}          # absolutas (pantalla)
    sqp = {pin: SQ.get((ref, p['name'], round(p['x'], 2)), False) for p, pin in zip(ps, pins)}
    if tipo in ('TO92',):
        a, b = A['1'], A['3']
    elif tipo in ROTA:
        a, b = A['1'], A['2']
    else:
        a = b = None
    if a:
        th = math.atan2(b[1] - a[1], b[0] - a[0])
        cx, cy = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
    else:
        th = 0.0
        cx = sum(v[0] for v in A.values()) / len(A); cy = sum(v[1] for v in A.values()) / len(A)
    c_, s_ = math.cos(th), math.sin(th)
    loc = {k: (round((x - cx) * c_ + (y - cy) * s_, 3), round(-(x - cx) * s_ + (y - cy) * c_, 3)) for k, (x, y) in A.items()}
    if tipo in ('DO35', 'DO201'):
        sqp = {k: (k == '1') for k in sqp}
    fp = pcbnew.FOOTPRINT(board)
    fp.SetFPID(pcbnew.LIB_ID('UCSA_PWM', FPN.get(ref, tipo)))
    if tipo == 'TO92':
        assert FPN[ref].endswith('_B2') == (loc['2'][1] > 0), ref
    fp.SetReference(ref); fp.SetValue(VAL.get(ref, ''))
    fp.SetPath(pcbnew.KIID_PATH('/' + SUUID[ref]))
    V = lambda x, y: pcbnew.VECTOR2I(mm(x), mm(y))
    for pin, (lx, ly) in sorted(loc.items(), key=lambda kv: int(kv[0])):
        pad = pcbnew.PAD(fp)
        pad.SetNumber(pin)
        shp, (w, h) = forma_pad(tipo, sqp[pin])
        pad.SetShape(shp); pad.SetAttribute(pcbnew.PAD_ATTRIB_PTH); pad.SetLayerSet(pad.PTHMask())
        pad.SetSize(V(w, h)); pad.SetDrillSize(V(1.0, 1.0))
        pad.SetPosition(V(lx, ly)); pad.SetLocalCoord()
        pad.SetNet(net(esq[(ref, pin)]))
        if ref in ('C5', 'LED1') and esq[(ref, pin)] == 'GND':
            pad.SetZoneConnection(pcbnew.ZONE_CONNECTION_FULL)
        fp.Add(pad)
    seg, cir, rp = silk_local(tipo, ref, loc, None)
    for (p0, p1) in seg:
        sh = pcbnew.FP_SHAPE(fp, pcbnew.SHAPE_T_SEGMENT); sh.SetStart(V(*p0)); sh.SetEnd(V(*p1))
        sh.SetLayer(F_FAB); sh.SetWidth(mm(0.12)); sh.SetLocalCoord(); fp.Add(sh)
    for (c0, r) in cir:
        sh = pcbnew.FP_SHAPE(fp, pcbnew.SHAPE_T_CIRCLE); sh.SetCenter(V(*c0)); sh.SetEnd(V(c0[0] + r, c0[1]))
        sh.SetLayer(F_FAB); sh.SetWidth(mm(0.12)); sh.SetLocalCoord(); fp.Add(sh)
    fp.Reference().SetPosition(V(*rp)); fp.Reference().SetLocalCoord(); fp.Reference().SetLayer(F_FAB)
    fp.Reference().SetTextSize(V(1.1, 1.1)); fp.Reference().SetTextThickness(mm(0.16)); fp.Reference().SetKeepUpright(True)
    fp.Value().SetPosition(V(0, 0)); fp.Value().SetLocalCoord(); fp.Value().SetLayer(F_FAB)
    fp.Value().SetTextSize(V(0.9, 0.9)); fp.Value().SetKeepUpright(True)
    m = 0.25
    _hw = {pin: (forma_pad(tipo, sqp[pin])[1]) for pin in loc}
    xa = min(lx - _hw[k][0] / 2 for k, (lx, ly) in loc.items()) - m
    xb = max(lx + _hw[k][0] / 2 for k, (lx, ly) in loc.items()) + m
    ya = min(ly - _hw[k][1] / 2 for k, (lx, ly) in loc.items()) - m
    yb = max(ly + _hw[k][1] / 2 for k, (lx, ly) in loc.items()) + m
    for p0, p1 in (((xa, ya), (xb, ya)), ((xb, ya), (xb, yb)), ((xb, yb), (xa, yb)), ((xa, yb), (xa, ya))):
        sh = pcbnew.FP_SHAPE(fp, pcbnew.SHAPE_T_SEGMENT); sh.SetStart(V(*p0)); sh.SetEnd(V(*p1))
        sh.SetLayer(F_CRT); sh.SetWidth(mm(0.05)); sh.SetLocalCoord(); fp.Add(sh)
    fp.SetOrientation(pcbnew.EDA_ANGLE(-math.degrees(th), pcbnew.DEGREES_T))
    fp.SetPosition(V(cx, cy))
    # control: los pads quedan donde están en la placa real
    for pad in fp.Pads():
        x, y = pcbnew.ToMM(pad.GetPosition().x), pcbnew.ToMM(pad.GetPosition().y)
        ex, ey = A[pad.GetNumber()]
        assert abs(x - ex) < 0.01 and abs(y - ey) < 0.01, (ref, pad.GetNumber(), x, y, ex, ey)
    if ref in ('Q2',) or tipo == 'TO92':
        pass
    board.Add(fp)
    HUELLAS[ref] = fp

# W1: el puente de alambre se dibuja como pista en el cobre superior (es un cable del lado de componentes)
w1 = HUELLAS['W1']
pw = sorted(w1.Pads(), key=lambda p: p.GetNumber())
tr = pcbnew.PCB_TRACK(board)
tr.SetStart(pw[0].GetPosition()); tr.SetEnd(pw[1].GetPosition()); tr.SetWidth(mm(0.8)); tr.SetLayer(pcbnew.F_Cu)
tr.SetNet(net('+12V')); board.Add(tr)

# agujeros de fijación (en las marcas de las esquinas del cobre)
for k, (x, y) in enumerate([(11.5, 6.5), (88.5, 6.5), (11.5, 93.5), (88.5, 93.5)]):
    fp = pcbnew.FOOTPRINT(board)
    fp.SetFPID(pcbnew.LIB_ID('UCSA_PWM', 'MountingHole_3.2mm_M3'))
    fp.SetPosition(KP(x, y)); fp.SetReference(f'H{k + 1}'); fp.SetValue('M3')
    if f'H{k + 1}' in SUUID:
        fp.SetPath(pcbnew.KIID_PATH('/' + SUUID[f'H{k + 1}']))
    pad = pcbnew.PAD(fp)
    pad.SetNumber(''); pad.SetShape(pcbnew.PAD_SHAPE_CIRCLE); pad.SetAttribute(pcbnew.PAD_ATTRIB_NPTH)
    pad.SetLayerSet(pad.UnplatedHoleMask())
    pad.SetSize(pcbnew.VECTOR2I(mm(3.2), mm(3.2))); pad.SetDrillSize(pcbnew.VECTOR2I(mm(3.2), mm(3.2)))
    pad.SetPosition(KP(x, y)); pad.SetLocalCoord()
    fp.Add(pad)
    circ(F_SILK, x, y, 3.4, parent=fp, f=KP)
    fp.Reference().SetVisible(False); fp.Value().SetVisible(False)
    fp.Reference().SetPosition(KP(x, y)); fp.Value().SetPosition(KP(x, y))
    board.Add(fp)

# ---------------------------------------------------------------- pistas (cobre inferior)
for t in dat['tracks']:
    tr = pcbnew.PCB_TRACK(board)
    tr.SetStart(K(t['x1'], t['y1'])); tr.SetEnd(K(t['x2'], t['y2']))
    tr.SetWidth(mm(t['w'])); tr.SetLayer(pcbnew.B_Cu)
    tr.SetNet(net(REN.get(t['net'], t['net'])))
    board.Add(tr)

# ---------------------------------------------------------------- plano de masa (GND) en el cobre inferior
z = pcbnew.ZONE(board)
z.SetLayer(pcbnew.B_Cu); z.SetNet(net('GND'))
ol = z.Outline(); ol.NewOutline()
for x, y in [(1.5, 1.5), (83.5, 1.5), (83.5, 93.5), (1.5, 93.5)]:
    ol.Append(K(x, y))
z.SetLocalClearance(mm(0.55)); z.SetMinThickness(mm(0.4))
z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL)
z.SetThermalReliefGap(mm(0.5)); z.SetThermalReliefSpokeWidth(mm(0.8))
z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
z.SetZoneName('GND')
board.Add(z)

# reglas
ds.m_MinClearance = mm(0.4)
nc = ds.m_NetSettings.m_DefaultNetClass
nc.SetClearance(mm(0.4)); nc.SetTrackWidth(mm(1.0))
pcbnew.SaveBoard(PROY + '.kicad_pcb', board)
# biblioteca de huellas del proyecto (una copia de cada huella, en su posición de origen)
import os, shutil
LIB = os.path.join(os.path.dirname(PROY), 'UCSA_PWM.pretty')
shutil.rmtree(LIB, ignore_errors=True)
io = pcbnew.IO_MGR.PluginFind(pcbnew.IO_MGR.KICAD_SEXP)
io.FootprintLibCreate(LIB)
hechas = {}
for f_ in board.GetFootprints():
    nm = f_.GetFPID().GetLibItemName().wx_str()
    c_ = pcbnew.FOOTPRINT(f_)
    c_.SetOrientation(pcbnew.EDA_ANGLE(0, pcbnew.DEGREES_T)); c_.SetPosition(pcbnew.VECTOR2I(0, 0))
    for p_ in c_.Pads():
        p_.SetNetCode(0)
    c_.SetReference('REF**'); c_.SetPath(pcbnew.KIID_PATH())
    firma = sorted((p_.GetNumber(), p_.GetPos0().x, p_.GetPos0().y, p_.GetShape(), p_.GetSize().x, p_.GetSize().y) for p_ in c_.Pads())
    if nm in hechas:
        assert hechas[nm] == firma, ('huellas distintas con el mismo nombre', nm)
        continue
    hechas[nm] = firma
    io.FootprintSave(LIB, c_)
open(os.path.join(os.path.dirname(PROY), 'fp-lib-table'), 'w').write(
    '(fp_lib_table\n  (version 7)\n  (lib (name "UCSA_PWM")(type "KiCad")(uri "${KIPRJMOD}/UCSA_PWM.pretty")(options "")(descr "Huellas de la placa PWM v4"))\n)\n')
print('biblioteca', len(hechas), 'huellas')
board = pcbnew.LoadBoard(PROY + '.kicad_pcb')
board.BuildConnectivity()
pcbnew.ZONE_FILLER(board).Fill(board.Zones())
pcbnew.SaveBoard(PROY + '.kicad_pcb', board)
print('placa guardada', len(HUELLAS) + 4, 'huellas', len(dat['tracks']), 'pistas', len(NETS), 'redes')
