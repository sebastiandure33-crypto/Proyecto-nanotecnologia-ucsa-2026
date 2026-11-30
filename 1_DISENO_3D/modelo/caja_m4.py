#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Caja, tapa con guías de luz, perilla con prolongador, base y soporte de motor para la placa
"Control PWM de motor + indicador de 5 LED" (UCSA 2026, placa de 100 x 100 mm).

Uso:    python3 caja_m4.py [D1 D2 ...]      (D = diámetro del cuerpo del motor, en mm)
        Sin argumentos usa D_MOTOR y además genera las abrazaderas de MOTORES_VARIANTES.
Requiere: pip install manifold3d trimesh numpy rtree matplotlib
Unidades: mm.

Sistema de coordenadas de la CAJA: origen en la esquina exterior frontal-izquierda-inferior.
  x hacia la derecha, y hacia atrás (el frente es donde sale la perilla), z hacia arriba.
Sistema de coordenadas de la PLACA (el de los planos de la placa): origen en la esquina
  frontal-izquierda de la placa de 100 x 100, x a la derecha, y hacia atrás (LED al fondo).
Sistema de la BASE: origen en la esquina frontal-izquierda de la base, z = 0 en la mesa.

La placa apoya en 4 columnas del piso. Cuatro tornillos M3 bajan desde la tapa, pasan por
las columnas de la tapa, la placa y se roscan en las columnas del piso: un solo juego de
tornillos sujeta la tapa y la placa.
"""
import os
import sys
import math
import numpy as np
import trimesh
from manifold3d import Manifold, CrossSection, FillRule, JoinType

# =====================================================================
#  PARÁMETROS  (medir con calibre y ajustar si hace falta)
# =====================================================================
# --- Placa (coordenadas de la placa) ---
PL = 100.0                       # placa de 100 x 100
PCB_T = 1.6                      # espesor de la placa
AGUJEROS = [(11.5, 6.5), (88.5, 6.5), (11.5, 93.5), (88.5, 93.5)]   # marcas de las esquinas del cobre
AG_PLACA_D = 3.2                 # broca para los 4 agujeros de la placa
H_COMP = 25.0                    # altura del componente más alto sobre la placa
TOL_ALTO = 3.0                   # luz entre ese componente y la tapa

# Potenciómetro de 16 mm acostado, eje hacia el frente
POT_X = 46.7                     # x del eje en la placa
POT_TIP = 3.0                    # punta del eje: mm hacia adentro desde el borde frontal de la placa (foto: ~3)
POT_AX_H = 9.0                   # altura del eje sobre la cara de la placa
EJE_POT_D = 6.0                  # eje estriado de 6 mm (partido)
EJE_POT_LIBRE = 10.0             # largo del eje desde la punta hasta la rosca M7 (foto: ~10)
POT_ROT = 300.0                  # giro total del potenciómetro (grados)

# LED (centro de cada LED en la placa) y alto de su punta sobre la placa
LEDS = [(33.7, 85.75), (45.2, 85.75), (56.7, 85.75), (68.2, 85.75), (79.7, 85.75)]
LED_COL = ["verde", "verde", "amarillo", "amarillo", "rojo"]
LED_PWM = (65.55, 45.6)          # LED amarillo junto al 555 (muestra el PWM)
H_LED = 9.0                      # altura de la punta de los LED sobre la placa (foto: ~9)
TUBO_LUZ = 2.5                   # luz entre la punta del LED y el extremo del tubo

# Borneras (centro entre los 2 tornillos) y MOSFET
J1 = (12.9, 30.95)               # alimentación 12 V, el cable entra por la IZQUIERDA
J2 = (87.1, 22.95)               # motor, el cable entra por la DERECHA
Q1 = (73.65, 18.9)               # IRFZ44N parado, aleta hacia el frente

# --- Caja ---
T = 2.5                          # espesor de paredes
T_PISO = 2.5                     # espesor del piso
GAP = 2.0                        # luz entre la placa y la pared
STAND = 6.0                      # altura de las columnas del piso (debajo de la placa)
COL_PISO_D = 8.0                 # diámetro de las columnas del piso
PILOTO_M3 = 2.5                  # agujero guía para tornillo M3 autorroscante en plástico
PASO_M3 = 3.4                    # agujero pasante M3
R_EXT = 4.0                      # radio de las aristas verticales exteriores
AG_PERILLA_D = 12.0              # agujero del frente para el prolongador (holgura de 1 mm por lado)
CABLE_W, CABLE_H = 12.0, 9.0     # ventanas para los cables de las borneras
GRABADO = 0.6                    # profundidad de textos y escala

# --- Tapa ---
T_TAPA = 3.0
LABIO_H = 3.0                    # reborde que entra en la caja
LABIO_T = 1.6
LABIO_HOLG = 0.3                 # holgura por lado entre el reborde y la pared
COL_TAPA_D = 7.0                 # columnas de la tapa que bajan hasta la placa
COL_LUZ = 0.2                    # luz entre la columna y la placa (no pisa la placa)
TUBO_DI = 6.4                    # guía de luz: diámetro interior (LED de 5 mm con juego)
TUBO_DE = 8.4                    # diámetro exterior
TUBO_BOCA = 7.6                  # boca inferior abocinada (por si el LED quedó torcido)
RANURA_W, RANURA_L = 2.0, 18.0   # ventilación sobre el MOSFET

# --- Perilla ---
PER_D = 26.0                     # diámetro del agarre
PER_L = 14.0                     # largo del agarre
PER_SEP = 1.0                    # separación entre la perilla y el frente
PROL_D = 10.0                    # diámetro del prolongador
ENGANCHE = 8.0                   # cuánto entra el eje en el prolongador (nominal)
AGUJ_PER = 6.1                   # agujero para el eje estriado de 6 mm (el eje es partido: entra a presión)
ESTRIAS = 20

# --- Base ---
BASE_T = 5.0
BASE_X, BASE_Y = 210.0, 140.0
BASE_R = 6.0
CAJA_EN_BASE = (8.0, 20.0)       # posición de la esquina frontal-izquierda de la caja sobre la base
BOSS_D = 7.0                     # tetones del piso de la caja para atornillarla a la base
BOSS_H = 5.0
CABEZA_M3_D, CABEZA_M3_H = 6.5, 2.6   # alojamiento de cabeza M3 (debajo de la base)
TUERCA_M3_EC, TUERCA_M3_H = 5.9, 2.6  # alojamiento de tuerca M3 (entre caras 5,5 + holgura)
PATA_D, PATA_H = 10.5, 1.0            # rebaje para patas de goma autoadhesivas

# --- Motor ---
D_MOTOR = 37.0                   # diámetro del cuerpo del motor (37 mm = motorreductor típico de 12 V)
L_MOTOR = 60.0                   # largo del cuerpo (solo para el dibujo y la verificación)
EJE_MOTOR_D = 6.0                # eje del motor
EJE_MOTOR_PLANO = 5.5            # eje con cara plana "D" (0 = eje redondo)
EJE_MOTOR_L = 15.0
MOTOR_FRENTE_Y = 34.0            # cara frontal del motor (coordenadas de la base)
ABR_ANCHO = 14.0                 # ancho de la abrazadera (en y)
ABR_T = 4.0                      # espesor del fleje
ABR_OREJA = 9.0                  # oreja desde la pared del motor
ABR_HOLG = 0.2                   # holgura radial del alojamiento
ABR_APRIETE = 0.5                # luz entre fleje y cuna (es lo que aprieta)
DISCO_D = 36.0                   # disco indicador de giro
DISCO_T = 2.5
DISCO_CUBO_D, DISCO_CUBO_L = 12.0, 8.0
MOTORES_VARIANTES = [24.4, 27.7, 35.8, 37.0, 42.0]   # RS-370, RS-380/385, RS-540/550, 37 mm, RS-775

TORNILLOS_STD = [6, 8, 10, 12, 16, 20, 25, 30, 35, 40, 45, 50]
SEG = 96

# ---------------------------------------------------------------- derivados
X0 = T + GAP                                 # origen de la placa en la caja (x e y)
Z_PCB = T_PISO + STAND                       # cara inferior de la placa
Z_SUP = Z_PCB + PCB_T                        # cara superior de la placa
H_IN = STAND + PCB_T + H_COMP + TOL_ALTO     # alto interior
H_CAJA = T_PISO + H_IN                       # alto de la caja sin tapa
IN = PL + 2 * GAP                            # interior
OUT = IN + 2 * T                             # exterior
Z_TAPA = H_CAJA                              # cara inferior de la tapa
Z_TAPA_SUP = H_CAJA + T_TAPA
EJE_X = X0 + POT_X                           # eje del potenciómetro en la caja
EJE_Z = Z_SUP + POT_AX_H
Y_PUNTA = X0 + POT_TIP                       # punta del eje del potenciómetro
Y_PER0 = -PER_SEP                            # cara trasera de la perilla
Y_PROL1 = Y_PUNTA + ENGANCHE                 # extremo interior del prolongador
Z_TUBO = Z_SUP + H_LED + TUBO_LUZ            # extremo inferior de las guías de luz

OUTDIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
VAR = os.path.join(OUTDIR, "variantes")
IMP = os.path.join(OUTDIR, "impresion")


def P(x, y):
    """placa -> caja (x, y)"""
    return x + X0, y + X0


# =====================================================================
#  Utilidades
# =====================================================================
def cube(x0, x1, y0, y1, z0, z1):
    return Manifold.cube((x1 - x0, y1 - y0, z1 - z0)).translate((x0, y0, z0))


def cyl(r, z0, z1, x=0.0, y=0.0, seg=SEG, r2=None):
    return Manifold.cylinder(z1 - z0, r, r if r2 is None else r2, seg).translate((x, y, z0))


def cyl_y(r, y0, y1, x, z, seg=SEG, r2=None):
    """cilindro con eje paralelo a y, de y0 a y1"""
    m = Manifold.cylinder(y1 - y0, r, r if r2 is None else r2, seg)      # eje z, 0..L
    return m.rotate((-90, 0, 0)).translate((x, y0, z))


def cyl_x(r, x0, x1, y, z, seg=SEG):
    return Manifold.cylinder(x1 - x0, r, r, seg).rotate((0, 90, 0)).translate((x0, y, z))


def hull(*ms):
    return Manifold.batch_hull(list(ms))


def union(ms):
    ms = [m for m in ms if m is not None]
    return Manifold.batch_boolean(ms, __import__("manifold3d").OpType.Add) if len(ms) > 1 else ms[0]


def caja_redondeada(x0, y0, w, h, r, z0, z1):
    cs = CrossSection.square((w - 2 * r, h - 2 * r)).translate((r, r)).offset(r, JoinType.Round, circular_segments=SEG)
    return Manifold.extrude(cs, z1 - z0).translate((x0, y0, z0))


def vol(m):
    return m.volume()


def to_tm(m):
    mesh = m.to_mesh()
    return trimesh.Trimesh(vertices=np.asarray(mesh.vert_properties)[:, :3].astype(float),
                           faces=np.asarray(mesh.tri_verts), process=False)


def save(m, folder, name, quiet=False):
    os.makedirs(folder, exist_ok=True)
    tm = to_tm(m)
    path = os.path.join(folder, name)
    tm.export(path)
    ok = trimesh.load(path).is_watertight          # se comprueba el archivo tal como lo leerá el slicer
    if not quiet:
        print(f"  {name:34s} watertight={ok}  vol={tm.volume / 1000:6.2f} cm3  "
              f"masa PLA≈{tm.volume / 1000 * 1.24:5.1f} g  medidas={np.round(tm.extents, 1).tolist()}")
    return tm


def al_piso(m):
    b = m.bounding_box()
    return m.translate((0, 0, -b[2]))


# ---------------------------------------------------------------- textos
def texto2d(s, alto, peso="bold"):
    """CrossSection del texto, centrado en (0,0). alto = altura de las mayúsculas."""
    from matplotlib.textpath import TextPath
    from matplotlib.font_manager import FontProperties
    tp = TextPath((0, 0), s, size=alto / 0.729, prop=FontProperties(family="DejaVu Sans", weight=peso))
    polys = [np.asarray(p)[:-1] for p in tp.to_polygons(closed_only=True) if len(p) > 3]
    cs = CrossSection(polys, FillRule.EvenOdd)
    b = cs.bounds()
    return cs.translate((-(b[0] + b[2]) / 2, -(b[1] + b[3]) / 2))


def grabado(s, alto, prof=GRABADO, peso="bold", rot=0.0):
    """Sólido del texto apoyado en z=0 hacia abajo (z = -prof .. +0.1), centrado en (0,0)."""
    cs = texto2d(s, alto, peso)
    if rot:
        cs = cs.rotate(rot)
    return Manifold.extrude(cs, prof + 0.1).translate((0, 0, -prof))


def en_cara(m, cara, u, v, d):
    """Lleva un grabado hecho en el plano xy (hacia -z) a una cara de la caja.
    cara: 'arriba' (z=d) / 'frente' (y=0) / 'izq' (x=0) / 'der' (x=d) / 'atras' (y=d).
    (u, v): posición en la cara vista desde afuera (u a la derecha del observador, v hacia arriba)."""
    if cara == "arriba":
        return m.translate((u, v, d))
    if cara == "frente":          # observador en -y mirando +y: u = x, v = z, hacia adentro = +y
        return m.rotate((90, 0, 0)).translate((u, 0, v))
    if cara == "izq":             # observador en -x: u = -y, v = z, hacia adentro = +x
        return m.rotate((90, 0, 0)).rotate((0, 0, -90)).translate((0, -u, v))
    if cara == "der":             # observador en +x: u = +y, v = z, hacia adentro = -x
        return m.rotate((90, 0, 0)).rotate((0, 0, 90)).translate((d, u, v))
    raise ValueError(cara)


# =====================================================================
#  Fantasmas (placa y componentes, solo para dibujar y verificar)
# =====================================================================
def placa_ghost():
    m = cube(X0, X0 + PL, X0, X0 + PL, Z_PCB, Z_SUP)
    for x, y in AGUJEROS:
        X, Y = P(x, y)
        m = m - cyl(AG_PLACA_D / 2, Z_PCB - 1, Z_SUP + 1, X, Y, 32)
    return m


def _comp_box(x0, x1, y0, y1, h):
    X0_, Y0_ = P(x0, y0)
    X1_, Y1_ = P(x1, y1)
    return cube(X0_, X1_, Y0_, Y1_, Z_SUP, Z_SUP + h)


def componentes_ghost():
    """Envolventes simplificadas de los componentes (coordenadas de la caja). dict nombre -> Manifold"""
    g = {}
    # potenciómetro: eje, rosca con tuerca y cuerpo de 17 mm
    yp = Y_PUNTA
    g["eje del potenciómetro"] = cyl_y(EJE_POT_D / 2, yp, yp + EJE_POT_LIBRE, EJE_X, EJE_Z, 48)
    g["rosca y tuerca M7"] = cyl_y(3.5, yp + EJE_POT_LIBRE, yp + EJE_POT_LIBRE + 6.01, EJE_X, EJE_Z, 48) + \
        cyl_y(6.4, yp + EJE_POT_LIBRE + 1, yp + EJE_POT_LIBRE + 3, EJE_X, EJE_Z, 6)
    g["cuerpo del potenciómetro"] = cyl_y(8.5, yp + EJE_POT_LIBRE + 6, yp + EJE_POT_LIBRE + 15, EJE_X, EJE_Z, 48)
    # LED de 5 mm
    for i, (x, y) in enumerate(LEDS + [LED_PWM]):
        X, Y = P(x, y)
        nom = f"LED {i + 1}" if i < 5 else "LED PWM"
        g[nom] = cyl(2.5, Z_SUP, Z_SUP + H_LED - 2.5, X, Y, 32) + \
            Manifold.sphere(2.5, 32).translate((X, Y, Z_SUP + H_LED - 2.5)) + cyl(2.9, Z_SUP, Z_SUP + 1.0, X, Y, 32)
    # transistores TO-92 delante de cada LED
    for i, (x, y) in enumerate(LEDS):
        g[f"Q{i + 3} (TO-92)"] = _comp_box(x - 2.6, x + 2.6, 76.6, 80.4, 9.5)
    g["Q2 (TO-92)"] = _comp_box(18.5, 23.6, 61.6, 65.4, 9.5)
    # MOSFET parado, aleta hacia el frente (+ zona del disipador)
    g["Q1 IRFZ44N"] = _comp_box(Q1[0] - 5.2, Q1[0] + 5.2, Q1[1] - 4.8, Q1[1] + 1.2, 22.0)
    # borneras (5,08 mm), 10 mm de alto
    g["J1 bornera 12 V"] = _comp_box(J1[0] - 4.4, J1[0] + 3.4, J1[1] - 5.1, J1[1] + 5.1, 10.0)
    g["J2 bornera motor"] = _comp_box(J2[0] - 3.4, J2[0] + 4.4, J2[1] - 5.1, J2[1] + 5.1, 10.0)
    # capacitores y otros altos
    X, Y = P(29.1, 44.3)
    g["C1 electrolítico"] = cyl(5.2, Z_SUP, Z_SUP + 17.0, X, Y, 48)
    X, Y = P(16.5, 58.25)
    g["C5 electrolítico"] = cyl(3.2, Z_SUP, Z_SUP + 12.0, X, Y, 40)
    g["F1 fusible"] = _comp_box(16.5, 22.7, 43.5, 53.0, 10.0)
    g["U1 NE555"] = _comp_box(41.6, 51.6, 29.6, 40.2, 5.0)
    g["D1 1N5822"] = _comp_box(26.5, 39.8, 50.9, 56.3, 5.5)
    g["D4 1N5822"] = _comp_box(77.7, 83.1, 31.0, 44.2, 5.5)
    # zona reservada para el disipador del MOSFET (marcada en la serigrafía)
    g["zona del disipador"] = _comp_box(65.9, 82.9, 4.2, 13.6, H_COMP)
    return g


def tornillo_ghost(x, y, z_cabeza, L, d=3.0):
    return cyl(d / 2, z_cabeza - L, z_cabeza, x, y, 24) + cyl(2.75, z_cabeza, z_cabeza + 2.4, x, y, 24)


def largo_tornillo(z_cabeza, z_punta_min, z_punta_max):
    """Largo estándar cuya punta queda entre z_punta_min y z_punta_max (la más larga posible)."""
    ok = [L for L in TORNILLOS_STD if z_punta_min <= z_cabeza - L <= z_punta_max]
    return max(ok) if ok else None


# =====================================================================
#  Piezas
# =====================================================================
def tornillos_tapa():
    """Largo del tornillo de la tapa y altura de su punta."""
    L = largo_tornillo(Z_TAPA_SUP, 1.0, Z_PCB - 5.0)
    return L, Z_TAPA_SUP - L


def make_caja():
    m = caja_redondeada(0, 0, OUT, OUT, R_EXT, 0, H_CAJA)
    m = m - caja_redondeada(T, T, IN, IN, 1.5, T_PISO, H_CAJA + 1)
    L, zp = tornillos_tapa()
    # columnas del piso (la placa apoya acá; el tornillo de la tapa se rosca en ellas)
    for x, y in AGUJEROS:
        X, Y = P(x, y)
        m = m + cyl(COL_PISO_D / 2, T_PISO - 0.01, Z_PCB, X, Y)
        m = m - cyl(PILOTO_M3 / 2, zp - 0.8, Z_PCB + 1, X, Y, 32)
    # tetones de las esquinas (tornillos desde abajo de la base), unidos a las paredes
    for cx, cy in ((1, 1), (-1, 1), (1, -1), (-1, -1)):
        bx = 8.0 if cx > 0 else OUT - 8.0
        by = 8.0 if cy > 0 else OUT - 8.0
        ex = T + 0.5 if cx > 0 else OUT - T - 0.5
        ey = T + 0.5 if cy > 0 else OUT - T - 0.5
        boss = hull(cyl(BOSS_D / 2, T_PISO - 0.01, T_PISO + BOSS_H, bx, by),
                    cube(min(ex, bx) - 0.5, max(ex, bx) + 0.5, min(ey, by) - 0.5, max(ey, by) + 0.5,
                         T_PISO - 0.01, T_PISO + BOSS_H))
        m = m + boss
        m = m - cyl(PILOTO_M3 / 2, -1, T_PISO + BOSS_H - 1.0, bx, by, 32)
    # frente: agujero del prolongador + escala grabada
    m = m - cyl_y(AG_PERILLA_D / 2, -1, T + 1, EJE_X, EJE_Z)
    m = m - escala_frente()
    # ventanas para los cables
    for (x, y), cara in ((J1, "izq"), (J2, "der")):
        X, Y = P(x, y)
        z0 = Z_SUP - 0.5
        cs = CrossSection.square((CABLE_W - 4, CABLE_H - 4)).translate((2, 2)).offset(2, JoinType.Round, circular_segments=48)
        v = Manifold.extrude(cs, T + 2).rotate((90, 0, 0)).rotate((0, 0, 90))      # x∈[-?], y∈[0,W], z∈[0,H]
        b = v.bounding_box()
        xs = -1 - b[0] if cara == "izq" else OUT - T - 1 - b[0]
        m = m - v.translate((xs, Y - CABLE_W / 2 - b[1], z0 - b[2]))
    # textos en las paredes laterales
    zt = Z_SUP - 0.5 + CABLE_H + 5.5
    m = m - en_cara(grabado("12 V", 5.0), "izq", -(X0 + J1[1]), zt, 0)
    m = m - en_cara(grabado("MOTOR", 5.0), "der", X0 + J2[1], zt, OUT)
    return m


def escala_frente():
    """Escala MIN-MAX grabada alrededor del agujero de la perilla (vista desde el frente)."""
    cut = None
    n = 11
    r0 = PER_D / 2 + 1.5
    for i in range(n):
        a = math.radians(-POT_ROT / 2 + POT_ROT * i / (n - 1))       # 0 = arriba, + = horario
        largo = 2.0 + 2.2 * i / (n - 1)                              # crece hacia MAX
        ancho = 0.8 + 0.5 * i / (n - 1)
        cs = CrossSection.square((ancho, largo)).translate((-ancho / 2, r0))
        cs = cs.rotate(-math.degrees(a))
        t = Manifold.extrude(cs, GRABADO + 0.1).translate((0, 0, -GRABADO))
        t = en_cara(t, "frente", EJE_X, EJE_Z, 0)
        cut = t if cut is None else cut + t
    for s, sg in (("MIN", -1), ("MAX", 1)):
        a = math.radians(sg * (POT_ROT / 2 - 18))
        r = r0 + 9.5
        u, v = EJE_X + r * math.sin(a), EJE_Z + r * math.cos(a)
        v = max(v, 4.0)
        cut = cut + en_cara(grabado(s, 3.6), "frente", u, v, 0)
    cut = cut + en_cara(grabado("VELOCIDAD", 3.6), "frente", EJE_X + 38, EJE_Z, 0)
    return cut


def make_tapa():
    m = caja_redondeada(0, 0, OUT, OUT, R_EXT, Z_TAPA, Z_TAPA_SUP)
    # reborde que entra en la caja
    a0 = T + LABIO_HOLG
    lab = caja_redondeada(a0, a0, OUT - 2 * a0, OUT - 2 * a0, 1.2, Z_TAPA - LABIO_H, Z_TAPA + 0.01) - \
        caja_redondeada(a0 + LABIO_T, a0 + LABIO_T, OUT - 2 * a0 - 2 * LABIO_T, OUT - 2 * a0 - 2 * LABIO_T, 0.6,
                        Z_TAPA - LABIO_H - 1, Z_TAPA + 1)
    m = m + lab
    # columnas hasta la placa
    for x, y in AGUJEROS:
        X, Y = P(x, y)
        m = m + cyl(COL_TAPA_D / 2, Z_SUP + COL_LUZ, Z_TAPA + 0.01, X, Y)
        m = m - cyl(PASO_M3 / 2, Z_SUP, Z_TAPA_SUP + 1, X, Y, 32)
    # guías de luz
    for x, y in LEDS + [LED_PWM]:
        X, Y = P(x, y)
        m = m + cyl(TUBO_DE / 2, Z_TUBO, Z_TAPA + 0.01, X, Y)
        m = m - cyl(TUBO_DI / 2, Z_TUBO - 1, Z_TAPA_SUP + 1, X, Y)
        m = m - cyl(TUBO_BOCA / 2, Z_TUBO - 0.01, Z_TUBO + 1.2, X, Y, r2=TUBO_DI / 2)
        m = m - cyl(TUBO_DI / 2, Z_TAPA_SUP - 0.6, Z_TAPA_SUP + 0.01, X, Y, r2=TUBO_DI / 2 + 0.6)   # chaflán
    # ventilación sobre el MOSFET y la zona del disipador
    qx, qy = P(74.4, 0)
    for k in range(5):
        y = X0 + 7.0 + 4.6 * k
        cs = CrossSection.square((RANURA_L - RANURA_W, RANURA_W)).translate((-(RANURA_L - RANURA_W) / 2, -RANURA_W / 2))
        cs = cs.offset(RANURA_W / 2 - 0.01, JoinType.Round, circular_segments=24)
        m = m - Manifold.extrude(cs, T_TAPA + 2).translate((qx, y, Z_TAPA - 1))
    # textos
    ly = X0 + LEDS[0][1]
    m = m - en_cara(grabado("VELOCIDAD", 4.2), "arriba", X0 + (LEDS[0][0] + LEDS[-1][0]) / 2, ly - 9.0, Z_TAPA_SUP)
    for i, (x, y) in enumerate(LEDS):
        m = m - en_cara(grabado(str(i + 1), 3.0), "arriba", X0 + x, ly + 7.5, Z_TAPA_SUP)
    px, py = P(*LED_PWM)
    m = m - en_cara(grabado("PWM", 3.2), "arriba", px, py - 7.5, Z_TAPA_SUP)
    m = m - en_cara(grabado("CONTROL PWM", 5.0), "arriba", X0 + 32, X0 + 52, Z_TAPA_SUP)
    m = m - en_cara(grabado("DE MOTOR", 5.0), "arriba", X0 + 32, X0 + 44, Z_TAPA_SUP)
    m = m - en_cara(grabado("UCSA 2026", 4.0), "arriba", X0 + 32, X0 + 21, Z_TAPA_SUP)
    return m


def make_perilla():
    """Perilla con prolongador (coordenadas de la caja: eje paralelo a y, agarre delante del frente)."""
    y_frente = Y_PER0 - PER_L
    # agarre con estrías y chaflán
    g = cyl_y(PER_D / 2 - 1.2, y_frente, y_frente + 1.2, EJE_X, EJE_Z, r2=PER_D / 2) + \
        cyl_y(PER_D / 2, y_frente + 1.2, Y_PER0, EJE_X, EJE_Z)
    for k in range(ESTRIAS):
        a = 2 * math.pi * k / ESTRIAS
        x, z = EJE_X + (PER_D / 2 + 0.6) * math.sin(a), EJE_Z + (PER_D / 2 + 0.6) * math.cos(a)
        g = g - cyl_y(1.5, y_frente + 3.0, Y_PER0 + 1, x, z, 24)
    # marca: ranura en la cara frontal desde el centro hacia arriba + muesca en el borde
    g = g - cube(EJE_X - 0.9, EJE_X + 0.9, y_frente - 1, y_frente + 1.0, EJE_Z + 3.5, EJE_Z + PER_D / 2 + 1)
    g = g - hull(cube(EJE_X - 0.01, EJE_X + 0.01, y_frente - 1, Y_PER0 + 1, EJE_Z + PER_D / 2 - 0.01, EJE_Z + PER_D / 2 + 1),
                 cube(EJE_X - 1.6, EJE_X + 1.6, y_frente - 1, Y_PER0 + 1, EJE_Z + PER_D / 2 + 0.8, EJE_Z + PER_D / 2 + 1))
    # flecha en la cara trasera que apunta a la escala del frente
    g = g - cube(EJE_X - 0.8, EJE_X + 0.8, Y_PER0 - 0.6, Y_PER0 + 0.1, EJE_Z + 8.0, EJE_Z + PER_D / 2 + 0.1)
    # prolongador
    p = cyl_y(PROL_D / 2, Y_PER0 - 0.01, Y_PROL1 - 0.6, EJE_X, EJE_Z) + \
        cyl_y(PROL_D / 2, Y_PROL1 - 0.6, Y_PROL1, EJE_X, EJE_Z, r2=PROL_D / 2 - 0.6)
    m = g + p
    # agujero del eje: llega 2,5 mm más adentro del enganche nominal (por si la punta está más cerca)
    m = m - cyl_y(AGUJ_PER / 2, Y_PROL1 - ENGANCHE - 2.5, Y_PROL1 + 1, EJE_X, EJE_Z, 48)
    m = m - cyl_y(AGUJ_PER / 2 + 0.6, Y_PROL1 - 0.6, Y_PROL1 + 0.01, EJE_X, EJE_Z, 48, r2=AGUJ_PER / 2)  # chaflán de entrada
    m = m - cyl_y(AGUJ_PER / 2 + 0.6, Y_PROL1 - 0.01, Y_PROL1 + 1, EJE_X, EJE_Z, 48)
    return m


def perilla_impresion(m):
    """Cara frontal de la perilla sobre la cama, prolongador hacia arriba."""
    m = m.translate((-EJE_X, 0, -EJE_Z)).rotate((90, 0, 0))
    return al_piso(m)


# ---------------------------------------------------------------- base y motor
def z_eje_motor(D):
    return BASE_T + max(D / 2 + 2.0, DISCO_D / 2 + 3.0)


def motor_x():
    x_caja1 = CAJA_EN_BASE[0] + OUT
    return (x_caja1 + BASE_X) / 2 + 2


def abr_y():
    return MOTOR_FRENTE_Y + 3.0 + ABR_ANCHO / 2


def agujeros_abrazadera(D):
    xm = motor_x()
    s = D / 2 + ABR_HOLG + ABR_OREJA / 2 + 0.5
    return [(xm - s, abr_y()), (xm + s, abr_y())]


def oreja_t(D):
    """Espesor de las orejas del fleje: el mínimo (ABR_T) o algo más, para que la punta del tornillo
    estándar quede justo al ras de la cara inferior de la base (atraviesa toda la tuerca)."""
    ze = z_eje_motor(D)
    L = next(L for L in TORNILLOS_STD if L >= ze + ABR_T - 0.01)
    return L - ze


def tornillos_abrazadera(D):
    zc = z_eje_motor(D) + oreja_t(D)
    return round(zc), zc


def tornillos_base():
    """Tornillos caja -> base, desde abajo (cabeza en el rebaje de la base)."""
    z_apoyo = CABEZA_M3_H
    z_max = BASE_T + T_PISO + BOSS_H - 1.5            # fondo del agujero guía menos 0,5
    L = max(l for l in TORNILLOS_STD if z_apoyo + l <= z_max)
    return L, z_apoyo + L - BASE_T


def make_base(D=D_MOTOR):
    m = caja_redondeada(0, 0, BASE_X, BASE_Y, BASE_R, 0, BASE_T)
    cx, cy = CAJA_EN_BASE
    # tornillos de la caja (desde abajo): pasante + alojamiento de la cabeza
    for bx, by in ((8, 8), (OUT - 8, 8), (8, OUT - 8), (OUT - 8, OUT - 8)):
        m = m - cyl(PASO_M3 / 2, -1, BASE_T + 1, cx + bx, cy + by, 32)
        m = m - cyl(CABEZA_M3_D / 2, -1, CABEZA_M3_H, cx + bx, cy + by, 40)
    # marco guía de la caja (1 mm de alto)
    m = m + (caja_redondeada(cx - 2.2, cy - 2.2, OUT + 4.4, OUT + 4.4, R_EXT + 2.2, BASE_T - 0.01, BASE_T + 1.2) -
             caja_redondeada(cx - 0.3, cy - 0.3, OUT + 0.6, OUT + 0.6, R_EXT + 0.3, BASE_T - 1, BASE_T + 2))
    # abrazadera del motor: pasantes + tuercas abajo
    for x, y in agujeros_abrazadera(D):
        m = m - cyl(PASO_M3 / 2, -1, BASE_T + 1, x, y, 32)
        m = m - cyl(TUERCA_M3_EC / math.sqrt(3), -1, TUERCA_M3_H, x, y, 6).rotate((0, 0, 0))
    # marca de posición de la cuna (0,6 mm)
    xm = motor_x()
    w = D + 2 * (ABR_HOLG + ABR_OREJA + 1)
    m = m - (cube(xm - w / 2 - 1.2, xm + w / 2 + 1.2, abr_y() - ABR_ANCHO / 2 - 1.2, abr_y() + ABR_ANCHO / 2 + 1.2,
                  BASE_T - 0.6, BASE_T + 1) -
             cube(xm - w / 2 - 0.3, xm + w / 2 + 0.3, abr_y() - ABR_ANCHO / 2 - 0.3, abr_y() + ABR_ANCHO / 2 + 0.3,
                  BASE_T - 2, BASE_T + 2))
    # rebajes para patas de goma
    for x, y in ((12, 12), (BASE_X - 12, 12), (12, BASE_Y - 12), (BASE_X - 12, BASE_Y - 12)):
        m = m - cyl(PATA_D / 2, -1, PATA_H, x, y, 48)
    # textos
    yt = (MOTOR_FRENTE_Y + L_MOTOR + BASE_Y) / 2
    m = m - en_cara(grabado("CONTROL PWM DE MOTOR", 4.0), "arriba", xm, yt + 7.0, BASE_T)
    m = m - en_cara(grabado("UCSA 2026", 4.0), "arriba", xm, yt, BASE_T)
    m = m - en_cara(grabado(f"MOTOR Ø{fmt(D)}", 3.4), "arriba", xm, yt - 7.0, BASE_T)
    return m


def fmt(v):
    s = f"{v:.1f}".replace(".", ",")
    return s[:-2] if s.endswith(",0") else s


def make_cuna(D=D_MOTOR):
    """Cuna inferior de la abrazadera (coordenadas de la base)."""
    xm, ym = motor_x(), abr_y()
    ze = z_eje_motor(D)
    r = D / 2 + ABR_HOLG
    w = r + ABR_OREJA + 0.5
    m = cube(xm - w, xm + w, ym - ABR_ANCHO / 2, ym + ABR_ANCHO / 2, BASE_T, ze - ABR_APRIETE)
    m = m - cyl_y(r, ym - ABR_ANCHO, ym + ABR_ANCHO, xm, ze)
    for x, y in agujeros_abrazadera(D):
        m = m - cyl(PASO_M3 / 2, BASE_T - 1, ze + 1, x, y, 32)
    # chaflanes de los bordes superiores del asiento
    return m


def make_fleje(D=D_MOTOR):
    """Fleje superior de la abrazadera (coordenadas de la base, ya montado)."""
    xm, ym = motor_x(), abr_y()
    ze = z_eje_motor(D)
    r = D / 2 + ABR_HOLG
    w = r + ABR_OREJA + 0.5
    arco = cyl_y(r + ABR_T, ym - ABR_ANCHO / 2, ym + ABR_ANCHO / 2, xm, ze) - \
        cyl_y(r, ym - ABR_ANCHO, ym + ABR_ANCHO, xm, ze)
    arco = arco ^ cube(xm - w - 1, xm + w + 1, ym - ABR_ANCHO, ym + ABR_ANCHO, ze, ze + r + ABR_T + 1)
    orejas = cube(xm - w, xm + w, ym - ABR_ANCHO / 2, ym + ABR_ANCHO / 2, ze, ze + oreja_t(D)) - \
        cyl_y(r, ym - ABR_ANCHO, ym + ABR_ANCHO, xm, ze)
    m = arco + orejas
    for x, y in agujeros_abrazadera(D):
        m = m - cyl(PASO_M3 / 2, ze - 1, ze + oreja_t(D) + 1, x, y, 32)
    return m


def fleje_impresion(m):
    """De costado: el perfil del arco apoya en la cama (sin voladizos)."""
    return al_piso(m.rotate((90, 0, 0)))


def make_disco(D=D_MOTOR):
    """Disco indicador de giro en el eje del motor (coordenadas de la base, ya montado)."""
    xm = motor_x()
    ze = z_eje_motor(D)
    y1 = MOTOR_FRENTE_Y - 2.0              # cara trasera del cubo (2 mm delante del motor)
    y0 = y1 - DISCO_CUBO_L
    m = cyl_y(DISCO_D / 2, y0, y0 + DISCO_T, xm, ze) + cyl_y(DISCO_CUBO_D / 2, y0, y1, xm, ze)
    # 3 ventanas desiguales: se ve claramente el sentido y la velocidad
    for k, (a0, a1) in enumerate(((10, 70), (130, 160), (220, 235))):
        pts = [(0.0, 0.0)]
        for t in np.linspace(math.radians(a0), math.radians(a1), 16):
            pts.append((math.sin(t), math.cos(t)))
        outer = [(p[0] * (DISCO_D / 2 - 3.0), p[1] * (DISCO_D / 2 - 3.0)) for p in pts[1:]]
        inner = [(p[0] * (DISCO_CUBO_D / 2 + 2.0), p[1] * (DISCO_CUBO_D / 2 + 2.0)) for p in pts[1:]][::-1]
        cs = CrossSection([np.array(outer + inner)], FillRule.NonZero)
        v = Manifold.extrude(cs, DISCO_T + 2).translate((0, 0, -1)).rotate((90, 0, 0))    # plano xz
        m = m - v.translate((xm, y0 + DISCO_T + 1 - 1, ze))
    # agujero del eje (con plano "D")
    bore = cyl_y(EJE_MOTOR_D / 2 + 0.05, y0 - 1, y1 + 1, xm, ze, 48)
    if EJE_MOTOR_PLANO:
        bore = bore - cube(xm - 10, xm + 10, y0 - 2, y1 + 2, ze - 10, ze - EJE_MOTOR_D / 2 - 0.05 + (EJE_MOTOR_D - EJE_MOTOR_PLANO))
        bore = bore.translate((0, 0, 0))
    m = m - bore
    return m


def disco_impresion(m):
    b = m.bounding_box()
    return al_piso(m.rotate((90, 0, 0)))


def motor_ghost(D=D_MOTOR):
    xm = motor_x()
    ze = z_eje_motor(D)
    m = cyl_y(D / 2, MOTOR_FRENTE_Y, MOTOR_FRENTE_Y + L_MOTOR, xm, ze)
    eje = cyl_y(EJE_MOTOR_D / 2, MOTOR_FRENTE_Y - EJE_MOTOR_L, MOTOR_FRENTE_Y + 0.01, xm, ze, 32)
    if EJE_MOTOR_PLANO:
        eje = eje - cube(xm - 10, xm + 10, MOTOR_FRENTE_Y - EJE_MOTOR_L - 1, MOTOR_FRENTE_Y - 1,
                         ze - 10, ze - EJE_MOTOR_D / 2 + (EJE_MOTOR_D - EJE_MOTOR_PLANO))
    return m, eje


def en_base(m):
    """caja -> base"""
    return m.translate((CAJA_EN_BASE[0], CAJA_EN_BASE[1], BASE_T))


# =====================================================================
#  Verificación
# =====================================================================
def verificar(caja, tapa, perilla, base, cuna, fleje, disco, D=D_MOTOR):
    res = {}
    g = componentes_ghost()
    placa = placa_ghost()
    res["placa ∩ caja"] = vol(placa ^ caja)
    res["placa ∩ tapa"] = vol(placa ^ tapa)
    res["tapa ∩ caja"] = vol(tapa ^ caja)
    peor = max(((k, vol(v ^ (caja + tapa))) for k, v in g.items()), key=lambda kv: kv[1])
    res["componentes ∩ caja/tapa (peor: " + peor[0] + ")"] = peor[1]
    piezas_pot = g["rosca y tuerca M7"] + g["cuerpo del potenciómetro"]
    res["perilla ∩ caja"] = vol(perilla ^ caja)
    res["perilla ∩ rosca/cuerpo del potenciómetro"] = vol(perilla ^ piezas_pot)
    res["perilla ∩ eje del potenciómetro"] = vol(perilla ^ g["eje del potenciómetro"])
    # tolerancia de posición de la placa: la perilla corrida ±1 mm en x y z no toca el frente
    worst = 0.0
    for k in range(8):                       # corrida 0,9 mm en 8 direcciones
        a = 2 * math.pi * k / 8
        worst = max(worst, vol(perilla.translate((0.9 * math.cos(a), 0, 0.9 * math.sin(a))) ^ caja))
    res["perilla corrida 0,9 mm (placa desplazada) ∩ caja"] = worst
    L, zp = tornillos_tapa()
    sc = None
    for x, y in AGUJEROS:
        X, Y = P(x, y)
        s = cyl(1.5, zp, Z_TAPA_SUP, X, Y, 24)
        sc = s if sc is None else sc + s
    res["tornillos M3 de la tapa ∩ componentes"] = vol(sc ^ union(list(g.values())))
    res["tornillos M3 de la tapa ∩ tapa (debe dar 0: pasantes)"] = vol(sc ^ tapa)
    # caja en la base
    cb = en_base(caja)
    res["caja ∩ base"] = vol(cb ^ base)
    mot, eje = motor_ghost(D)
    res["motor ∩ cuna/fleje/base"] = vol(mot ^ (cuna + fleje + base))
    res["cuna ∩ fleje (deben quedar separados 0,5)"] = vol(cuna ^ fleje)
    res["cuna ∩ base"] = vol(cuna ^ base)
    res["disco ∩ base/cuna/fleje/motor"] = vol(disco ^ (base + cuna + fleje + mot))
    res["disco ∩ eje del motor"] = vol(disco ^ eje)
    res["perilla y caja ∩ disco/motor/abrazadera"] = vol(en_base(perilla + caja + tapa) ^ (disco + mot + cuna + fleje))
    return res


def medidas():
    L, zp = tornillos_tapa()
    d = {}
    d["caja exterior (x × y × z)"] = f"{fmt(OUT)} × {fmt(OUT)} × {fmt(H_CAJA)} (con tapa {fmt(Z_TAPA_SUP)})"
    d["interior"] = f"{fmt(IN)} × {fmt(IN)} × {fmt(H_IN)}"
    d["cara superior de la placa"] = f"z = {fmt(Z_SUP)} desde la base de la caja"
    d["luz entre componentes (25 mm) y tapa"] = f"{fmt(Z_TAPA - Z_SUP - H_COMP)} mm"
    d["eje de la perilla"] = f"x = {fmt(EJE_X)} desde el borde izquierdo exterior, z = {fmt(EJE_Z)} desde abajo"
    d["punta del eje del potenciómetro"] = f"y = {fmt(Y_PUNTA)} desde la cara frontal exterior"
    d["prolongador"] = f"Ø{fmt(PROL_D)}, de y = {fmt(Y_PER0)} a {fmt(Y_PROL1)} (largo {fmt(Y_PROL1 - Y_PER0)}); agujero Ø{fmt(AGUJ_PER)} × {fmt(ENGANCHE + 2.5)}"
    d["guías de luz"] = f"Ø{fmt(TUBO_DE)}/Ø{fmt(TUBO_DI)}, terminan a {fmt(Z_TUBO - Z_SUP)} mm de la placa ({fmt(TUBO_LUZ)} sobre los LED)"
    d["tornillos de la tapa"] = f"4 × M3 × {L} (punta a z = {fmt(zp)}, rosca {fmt(Z_PCB - zp)} mm en la columna)"
    Lb, eng = tornillos_base()
    d["tornillos caja -> base"] = f"4 × M3 × {Lb} desde abajo (entran {fmt(eng)} mm en la caja)"
    return d


def main():
    args = [float(a) for a in sys.argv[1:]]
    motores = args or [D_MOTOR]
    print("=== Caja para la placa PWM + indicador (100 × 100) ===")
    caja, tapa, perilla = make_caja(), make_tapa(), make_perilla()
    for k, v in medidas().items():
        print(f"  {k:40s} {v}")
    print("\nSTL (variantes/):")
    save(caja, VAR, "caja.stl")
    save(al_piso(tapa.rotate((180, 0, 0))), VAR, "tapa.stl")
    save(perilla_impresion(perilla), VAR, "perilla.stl")
    for D in motores + ([d for d in MOTORES_VARIANTES if d not in motores] if not args else []):
        base, cuna, fleje, disco = make_base(D), make_cuna(D), make_fleje(D), make_disco(D)
        tag = f"D{fmt(D).replace(',', '_')}"
        sub = os.path.join(VAR, "motor_" + tag)
        print(f"\n--- Motor Ø{fmt(D)} (eje a {fmt(z_eje_motor(D) - BASE_T)} mm sobre la base) -> variantes/motor_{tag}/")
        save(base, sub, f"base_{tag}.stl")
        save(al_piso(cuna), sub, f"abrazadera_cuna_{tag}.stl")
        save(fleje_impresion(fleje), sub, f"abrazadera_fleje_{tag}.stl")
        save(disco_impresion(disco), sub, f"disco_indicador_{tag}.stl")
        L, zc = tornillos_abrazadera(D)
        print(f"  tornillos de la abrazadera: 2 × M3 × {L} + 2 tuercas M3 (orejas de {fmt(oreja_t(D))} mm)")
        res = verificar(caja, tapa, perilla, base, cuna, fleje, disco, D)
        print("  verificación (mm³ de choque, todo debe dar 0):")
        for k, v in res.items():
            print(f"     {k:58s} {v:8.3f}")
    # piezas para imprimir con el motor elegido
    D = motores[0]
    print(f"\nimpresion/ (motor Ø{fmt(D)}):")
    save(caja, IMP, "01_caja.stl")
    save(al_piso(tapa.rotate((180, 0, 0))), IMP, "02_tapa.stl")
    save(perilla_impresion(perilla), IMP, "03_perilla.stl")
    save(make_base(D), IMP, "04_base.stl")
    save(al_piso(make_cuna(D)), IMP, "05_abrazadera_cuna.stl")
    save(fleje_impresion(make_fleje(D)), IMP, "06_abrazadera_fleje.stl")
    save(disco_impresion(make_disco(D)), IMP, "07_disco_indicador.stl")
    exportar_glb(caja, tapa, perilla, D)


def exportar_glb(caja, tapa, perilla, D, nombre="ensamble_3D.glb"):
    """Conjunto armado con colores (para ver en el navegador o en el visor 3D de Windows)."""
    sc = trimesh.Scene()

    def add(m, rgba, nom):
        t = to_tm(m)
        t.visual = trimesh.visual.ColorVisuals(t, face_colors=np.tile(np.array(rgba, np.uint8), (len(t.faces), 1)))
        sc.add_geometry(t, node_name=nom, geom_name=nom)

    add(make_base(D), (60, 64, 70, 255), "base")
    add(en_base(caja), (45, 48, 54, 255), "caja")
    add(en_base(tapa), (70, 74, 80, 255), "tapa")
    add(en_base(perilla), (215, 120, 30, 255), "perilla")
    add(en_base(placa_ghost()), (205, 170, 110, 255), "placa")
    add(make_cuna(D), (60, 64, 70, 255), "cuna")
    add(make_fleje(D), (60, 64, 70, 255), "fleje")
    add(make_disco(D), (215, 120, 30, 255), "disco")
    mot, eje = motor_ghost(D)
    add(mot, (170, 175, 182, 255), "motor")
    add(eje, (200, 200, 205, 255), "eje_motor")
    path = os.path.join(OUTDIR, "modelo", nombre)
    sc.export(path)
    print(f"\n{nombre} -> 1_DISENO_3D/modelo/")


if __name__ == "__main__":
    main()
