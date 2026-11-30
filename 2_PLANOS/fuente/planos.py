"""Planos de la caja: genera un PDF A3 multipágina + un PNG por hoja (2_PLANOS/)."""
import sys
import os
import math
_AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(_AQUI, "..", "..", "1_DISENO_3D", "modelo"))
sys.path.insert(0, _AQUI)
import numpy as np
import caja_m4 as c
from lib_plano import *                                   # noqa: F401,F403
from lib_plano import Vista, hoja, num, corte_letras, VIS, THIN, INK, plt
from matplotlib.backends.backend_pdf import PdfPages

OUT = os.path.join(_AQUI, "..") + os.sep                  # 2_PLANOS/
TOTAL = 6
GRIS = "#d9d9d9"
GRIS2 = "#ececec"
FANT = dict(lw=THIN, ec="#8a8a8a", fc="none", z=1)

CAJA = c.make_caja()
TAPA = c.make_tapa()
PER = c.make_perilla()
D = c.D_MOTOR
BASE = c.make_base(D)
CUNA = c.make_cuna(D)
FLEJE = c.make_fleje(D)
DISCO = c.make_disco(D)
MOTOR, EJE_M = c.motor_ghost(D)
G = c.componentes_ghost()
PLACA = c.placa_ghost()


# ------------------------------------------------------------------ proyecciones / cortes
def p_xy(m): return m.project().to_polygons()
def p_xz(m): return m.rotate((-90, 0, 0)).project().to_polygons()
def p_yz(m): return m.rotate((0, 0, -90)).rotate((-90, 0, 0)).project().to_polygons()
def c_xz(m, y): return m.translate((0, -y, 0)).rotate((-90, 0, 0)).slice(0.0).to_polygons()
def c_yz(m, x): return m.translate((-x, 0, 0)).rotate((0, 0, -90)).rotate((-90, 0, 0)).slice(0.0).to_polygons()
def espejo(polys): return [np.c_[-np.asarray(p)[:, 0], np.asarray(p)[:, 1]] for p in polys]


def capas(m, eje, a0, a1, paso=0.4):
    """Cortes perpendiculares a `eje` donde cambia la sección, recorridos de a0 a a1."""
    out, prev = [], None
    sg = 1 if a1 > a0 else -1
    a = a0 + 0.05 * sg
    while (a1 - a) * sg > 0:
        if eje == "z":
            cs = m.slice(a)
        elif eje == "y":
            cs = m.translate((0, -a, 0)).rotate((-90, 0, 0)).slice(0.0)
        else:
            cs = m.translate((-a, 0, 0)).rotate((0, 0, -90)).rotate((-90, 0, 0)).slice(0.0)
        f = (cs.num_vert(), round(cs.area(), 1))
        if f != prev and cs.num_vert():
            out.append(cs.to_polygons())
            prev = f
        a += paso * sg
    return out


def vista(v, m, eje, a0, a1, fc=GRIS2, lw=VIS, mirror=False, z=2, paso=0.4):
    """Vista por capas: se dibuja de lo más lejano (a0) a lo más cercano (a1)."""
    for polys in capas(m, eje, a0, a1, paso):
        v.poligonos(espejo(polys) if mirror else polys, fc=fc, lw=lw, z=z)


def seccion(v, polys, lw=VIS, z=3):
    v.poligonos(polys, lw=lw, fc="white", hatch="////", z=z)


def textos(fr, x, y, titulo, lineas, fs=7.2, dy=4.6):
    fr.text(x, y, titulo, fontsize=9, weight="bold")
    for i, t in enumerate(lineas):
        fr.text(x, y - 6 - i * dy, t, fontsize=fs)


def guardar(pdf, fig, nombre):
    pdf.savefig(fig)
    fig.savefig(OUT + nombre, dpi=110)
    plt.close(fig)


X0 = c.X0
COLS = [c.P(x, y) for x, y in c.AGUJEROS]
TUBOS = [c.P(x, y) for x, y in c.LEDS]
TPWM = c.P(*c.LED_PWM)


# ======================================================================================
#  HOJA 1 · CAJA
# ======================================================================================
def hoja_caja(pdf):
    fig, fr = hoja("Caja", 1, TOTAL, "1:1", "Medidas en mm · PLA · paredes 2,5 · tolerancia general ±0,2")
    O, H = c.OUT, c.H_CAJA
    # ---------------- vista superior
    v = Vista(fig, 22, 136, 140, 144, O / 2, O / 2, 1.0, "VISTA SUPERIOR", fr)
    vista(v, CAJA, "z", 0, H + 0.1)
    for x, y in COLS:
        v.cruz(x, y, 6)
    v.cotah(0, O, O + 9, O, O)
    v.cotav(0, O, -9, 0, 0)
    v.cotah(0, COLS[0][0], -7, 0, 0)
    v.cotah(0, COLS[1][0], -13, 0, 0)
    v.cotav(0, COLS[0][1], O + 6, O, O)
    v.cotav(0, COLS[2][1], O + 12, O, O)
    v.cotah(c.T, O - c.T, O - 12, O - c.T, O - c.T, txt="104 interior")
    v.nota(COLS[2][0] + 3, COLS[2][1] - 2.5, 30, 78, "4× columna Ø8 × 6\nguía Ø2,5 (tornillo de la tapa)")
    v.nota(8 + 2.5, 8 + 2.5, 30, 26, "4× tetón Ø7 × 5, guía Ø2,5\n(tornillos M3 × 8 desde la base)")
    v.nota(c.EJE_X, 0.3, c.EJE_X + 12, 14, "frente (perilla)")
    # ---------------- vista frontal
    v = Vista(fig, 22, 62, 140, 62, O / 2, 20, 1.0, "VISTA FRONTAL", fr)
    v.poligonos(p_xz(CAJA), fc=GRIS2)
    vista(v, CAJA, "y", c.T + 0.5, -0.1, paso=0.15)
    v.cruz(c.EJE_X, c.EJE_Z, 18)
    v.cotah(0, O, -6, 0, 0)
    v.cotah(0, c.EJE_X, H + 6, H, H)
    v.cotav(0, H, -7, 0, 0)
    v.cotav(0, c.EJE_Z, O + 7, O, O)
    v.diam(c.EJE_X, c.EJE_Z, c.AG_PERILLA_D / 2, 35, 26, "Ø12 (prolongador Ø10)")
    # ---------------- corte A-A por el eje de la perilla
    v = Vista(fig, 172, 214, 140, 62, O / 2, 20, 1.0, "CORTE A-A (por el eje de la perilla)", fr)
    seccion(v, c_yz(CAJA, c.EJE_X))
    v.poligonos(c_yz(PLACA, c.EJE_X + 0.01), **FANT)
    for k in ("eje del potenciómetro", "rosca y tuerca M7", "cuerpo del potenciómetro"):
        v.poligonos(p_yz(G[k]), **FANT)
    v.cotav(0, c.T_PISO, O + 6, O, O)
    v.cotav(0, c.Z_PCB, -16, 0, 0)
    v.cotav(0, c.EJE_Z, -8, 0, 0)
    v.cotah(0, c.T, H + 6, H, H)
    v.cotah(0, c.Y_PUNTA, -7, 0, 0)
    v.nota(70, c.Z_SUP, 76, 18, "placa (fantasma)")
    v.nota(c.Y_PUNTA + 20, c.EJE_Z + 4, 46, 32, "potenciómetro (fantasma)")
    # ---------------- lateral izquierda (desde -x) y derecha (desde +x)
    v = Vista(fig, 172, 138, 140, 62, -O / 2, 20, 1.0, "VISTA LATERAL IZQUIERDA (entrada 12 V)", fr)
    v.poligonos(espejo(p_yz(CAJA)), fc=GRIS2)
    vista(v, CAJA, "x", c.T + 0.5, -0.1, mirror=True, paso=0.15)
    y1 = X0 + c.J1[1]
    v.cotah(-O, -(y1 - c.CABLE_W / 2), -6, 0, 0)
    v.cotah(-(y1 - c.CABLE_W / 2), -(y1 + c.CABLE_W / 2), c.Z_SUP - 6, c.Z_SUP - 0.5, c.Z_SUP - 0.5)
    v.cotav(0, c.Z_SUP - 0.5, 7, -(y1 - c.CABLE_W / 2), -(y1 - c.CABLE_W / 2))
    v.cotav(c.Z_SUP - 0.5, c.Z_SUP - 0.5 + c.CABLE_H, -O - 7, -(y1 + c.CABLE_W / 2), -(y1 + c.CABLE_W / 2))
    v.texto(-O / 2, -12, "frente a la derecha", fs=6.5, c="#555")
    v = Vista(fig, 172, 62, 140, 62, O / 2, 20, 1.0, "VISTA LATERAL DERECHA (salida al motor)", fr)
    v.poligonos(p_yz(CAJA), fc=GRIS2)
    vista(v, CAJA, "x", O - c.T - 0.5, O + 0.1, paso=0.15)
    y2 = X0 + c.J2[1]
    v.cotah(0, y2 - c.CABLE_W / 2, -6, 0, 0)
    v.cotah(y2 - c.CABLE_W / 2, y2 + c.CABLE_W / 2, c.Z_SUP - 6, c.Z_SUP - 0.5, c.Z_SUP - 0.5)
    v.cotav(0, c.Z_SUP - 0.5, -7, y2 - c.CABLE_W / 2, y2 - c.CABLE_W / 2)
    v.texto(O / 2, -12, "frente a la izquierda", fs=6.5, c="#555")
    textos(fr, 322, 278, "NOTAS", [
        "Imprimir boca arriba, sin soportes.",
        "Ventanas de cables 12 × 9 (R2): el",
        "  borde inferior queda 0,5 debajo de",
        "  la cara de la placa.",
        "Escala MIN–MAX y textos grabados",
        "  0,6 mm. MIN a la izquierda: subir",
        "  la velocidad girando a la derecha.",
        "La placa apoya en las 4 columnas;",
        "  la tapa la aprieta desde arriba.",
        "Luz placa–pared: 2 mm por lado.",
        "",
        "Alturas (desde la base de la caja):",
        f"  piso {num(c.T_PISO)} · placa {num(c.Z_PCB)}–{num(c.Z_SUP)}",
        f"  eje de la perilla {num(c.EJE_Z)}",
        f"  borde de la caja {num(c.H_CAJA)} · tapa {num(c.Z_TAPA_SUP)}",
    ])
    guardar(pdf, fig, "hoja1_caja.png")


# ======================================================================================
#  HOJA 2 · TAPA
# ======================================================================================
def hoja_tapa(pdf):
    fig, fr = hoja("Tapa con guías de luz", 2, TOTAL, "1:1 (detalle 2,5:1)")
    O = c.OUT
    zt0, zt1 = c.Z_TAPA, c.Z_TAPA_SUP
    b = TAPA.bounding_box()
    # ---------------- vista superior
    v = Vista(fig, 22, 136, 140, 144, O / 2, O / 2, 1.0, "VISTA SUPERIOR", fr)
    vista(v, TAPA, "z", b[2], b[5] + 0.1, paso=0.5)
    for x, y in TUBOS + [TPWM]:
        v.cruz(x, y, 6)
    v.cotah(0, O, O + 9, O, O)
    v.cotav(0, O, -9, 0, 0)
    v.cotah(0, TUBOS[0][0], O + 3.5, O, O)
    v.cotah(TUBOS[0][0], TUBOS[1][0], TUBOS[0][1] + 8, TUBOS[0][1], TUBOS[0][1])
    v.cotav(0, TUBOS[0][1], O + 6, O, O)
    v.cotah(0, TPWM[0], -7, 0, 0)
    v.cotav(0, TPWM[1], O + 12, O, O)
    v.cotah(0, COLS[0][0], -13, 0, 0)
    v.cotav(0, COLS[0][1], -16, 0, 0)
    v.nota(TUBOS[4][0] + 2, TUBOS[4][1] + 2, O + 4, O + 6, "6× ventana Ø6,4\n(chaflán 0,6)")
    v.nota(COLS[3][0], COLS[3][1], O + 4, 76, "4× Ø3,4 (M3)")
    v.nota(c.X0 + 74.4 + 9, c.X0 + 7, O + 4, 18, "5 ranuras 2 × 18\n(paso 4,6)")
    # ---------------- vista inferior (espejada: así se ve dada vuelta)
    v = Vista(fig, 172, 136, 140, 144, -O / 2, O / 2, 1.0, "VISTA INFERIOR (dada vuelta)", fr)
    vista(v, TAPA, "z", b[5] + 0.1, b[2] - 0.1, mirror=True, paso=0.5)
    v.nota(-COLS[0][0], COLS[0][1], -64, 26, "columna Ø7 hasta 0,2 mm\nsobre la placa", ha="left")
    v.nota(-TUBOS[2][0], TUBOS[2][1] - 4, -O + 30, 70, "guía de luz Ø8,4 / Ø6,4")
    v.nota(-(O - c.T - c.LABIO_HOLG - 0.8), O / 2, -O / 2, O / 2 + 8, "reborde 1,6 × 3\n(holgura 0,3)")
    # ---------------- corte B-B por la fila de LED
    yc = TUBOS[0][1]
    v = Vista(fig, 22, 50, 140, 70, O / 2, 28, 1.0, "CORTE B-B (por la fila de LED)", fr)
    seccion(v, c_xz(TAPA, yc))
    v.poligonos(c_xz(PLACA, yc), **FANT)
    for i in range(5):
        v.poligonos(c_xz(G[f"LED {i + 1}"], yc), **FANT)
    v.cotav(c.Z_SUP, c.Z_TUBO, TUBOS[4][0] + 9, TUBOS[4][0], TUBOS[4][0])
    v.cotav(c.Z_SUP, c.Z_SUP + c.H_LED, TUBOS[0][0] - 9, TUBOS[0][0], TUBOS[0][0])
    v.cotav(c.Z_TUBO, zt1, O + 6, O, O)
    v.cotav(zt0, zt1, -6, 0, 0)
    v.cotav(zt0 - c.LABIO_H, zt0, -12, c.T, c.T)
    v.nota(TUBOS[2][0], c.Z_SUP + 4, TUBOS[2][0] + 6, c.Z_SUP - 6, "LED y placa (fantasma)")
    # ---------------- detalle 3:1 de una guía
    x, z0 = TUBOS[1][0], c.Z_TUBO
    v = Vista(fig, 180, 60, 80, 66, x, (z0 + zt1) / 2, 2.5, "DETALLE C: GUÍA DE LUZ (2,5:1)", fr)
    poly = c_xz(TAPA.trim_by_plane((1, 0, 0), x - 7.5).trim_by_plane((-1, 0, 0), -(x + 7.5)), yc)
    seccion(v, poly)
    v.cotah(x - c.TUBO_DE / 2, x + c.TUBO_DE / 2, z0 - 3, z0, z0)
    v.cotah(x - c.TUBO_DI / 2, x + c.TUBO_DI / 2, (z0 + zt0) / 2, (z0 + zt0) / 2, (z0 + zt0) / 2)
    v.cotav(z0, zt0, x + c.TUBO_DE / 2 + 3, x + c.TUBO_DE / 2, x + c.TUBO_DE / 2)
    v.cotav(zt0, zt1, x - 6, x - 4.5, x - 4.5)
    v.nota(x - c.TUBO_BOCA / 2 + 0.2, z0 + 0.4, x - 15, z0 + 3, "boca Ø7,6 × 1,2")
    v.nota(x + c.TUBO_DI / 2 + 0.3, zt1 - 0.3, x + 8, zt1 + 3, "chaflán 0,6")
    textos(fr, 285, 124, "NOTAS", [
        "Imprimir con la cara de arriba",
        "  sobre la cama (las guías y las",
        "  columnas quedan hacia arriba).",
        "Sin soportes.",
        "Textos grabados 0,6 mm.",
        f"Las guías terminan {num(c.TUBO_LUZ)} mm sobre",
        f"  la punta de los LED (LED de {num(c.H_LED)}",
        "  mm): cambiar H_LED si miden otro alto.",
    ])
    guardar(pdf, fig, "hoja2_tapa.png")


# ======================================================================================
#  HOJA 3 · PERILLA Y MONTAJE
# ======================================================================================
def hoja_perilla(pdf):
    fig, fr = hoja("Perilla con prolongador", 3, TOTAL, "2:1")
    ex, ez = c.EJE_X, c.EJE_Z
    yf = c.Y_PER0 - c.PER_L
    # ---------------- vista frontal 2:1
    v = Vista(fig, 22, 165, 110, 112, ex, ez, 2.0, "VISTA FRONTAL (2:1)", fr)
    vista(v, PER, "y", c.Y_PROL1 + 1, yf - 0.1, paso=0.3)
    v.cruz(ex, ez, 18)
    v.diam(ex, ez, c.PER_D / 2, 210, 12, "Ø26")
    v.diam(ex, ez, c.PER_D / 2 - 1.2, 330, 14, "Ø23,6 (chaflán 1,2)")
    v.nota(ex, ez + 9, ex + 10, ez + 20, "marca: ranura 1,8 × 1")
    v.nota(ex + 0.6, ez + c.PER_D / 2 + 0.6, ex - 14, ez + 21, "muesca en V")
    v.nota(ex + (c.PER_D / 2) * math.sin(math.radians(99)), ez + (c.PER_D / 2) * math.cos(math.radians(99)),
           ex + 18, ez - 18, "20 estrías R1,5")
    # ---------------- corte por el eje 2:1
    yc = (yf + c.Y_PROL1) / 2
    v = Vista(fig, 140, 165, 175, 112, yc, ez, 2.0, "CORTE D-D POR EL EJE (2:1)", fr)
    seccion(v, c_yz(PER, ex))
    v.eje(yf - 2, ez, c.Y_PROL1 + 2, ez)
    v.cotah(yf, c.Y_PER0, ez + c.PER_D / 2 + 5, ez + c.PER_D / 2, ez + c.PER_D / 2)
    v.cotah(c.Y_PER0, c.Y_PROL1, ez + c.PROL_D / 2 + 5, ez + c.PROL_D / 2, ez + c.PROL_D / 2)
    v.cotah(c.Y_PROL1 - c.ENGANCHE - 2.5, c.Y_PROL1, ez - c.PROL_D / 2 - 5, ez - c.AGUJ_PER / 2, ez - c.AGUJ_PER / 2)
    v.cotah(yf, c.Y_PROL1, ez - c.PER_D / 2 - 6, ez - c.PER_D / 2, ez - c.PROL_D / 2)
    v.cotav(ez - c.PROL_D / 2, ez + c.PROL_D / 2, c.Y_PROL1 + 6, c.Y_PROL1, c.Y_PROL1)
    v.cotav(ez - c.AGUJ_PER / 2, ez + c.AGUJ_PER / 2, c.Y_PROL1 + 12, c.Y_PROL1, c.Y_PROL1, d=1)
    v.cotav(ez - c.PER_D / 2, ez + c.PER_D / 2, yf - 6, yf, yf)
    v.nota(c.Y_PROL1 - 0.3, ez + c.AGUJ_PER / 2 + 0.3, c.Y_PROL1 + 4, ez + 11, "chaflán de entrada 0,6")
    v.texto(yf + c.PER_L / 2, ez - c.PER_D / 2 - 12, "frente de la perilla ← → hacia la caja", fs=6.5, c="#555")
    # ---------------- montaje 1:1 (corte por el eje)
    v = Vista(fig, 22, 58, 236, 96, 16, 21, 2.0, "MONTAJE: CORTE POR EL EJE (2:1)", fr)
    m = CAJA.trim_by_plane((0, -1, 0), -46) + TAPA.trim_by_plane((0, -1, 0), -46)
    seccion(v, c_yz(m, ex))
    v.poligonos(c_yz(PER, ex), lw=VIS, fc="#f6c58f", z=4)
    v.poligonos(c_yz(PLACA.trim_by_plane((0, -1, 0), -46), ex + 0.01), lw=VIS, fc="#e9d6a8", z=3)
    for k in ("eje del potenciómetro", "rosca y tuerca M7", "cuerpo del potenciómetro"):
        v.poligonos(c_yz(G[k], ex), lw=VIS, fc="#cfd2d6", z=5 if k.startswith("eje") else 3)
    v.cotah(0, c.Y_PUNTA, c.Z_SUP - 6, c.Z_PCB, c.Z_PCB)
    v.cotah(c.Y_PUNTA, c.Y_PROL1, ez + 8, ez + c.PROL_D / 2, ez + c.EJE_POT_D / 2)
    v.cotah(c.T + c.GAP, c.Y_PUNTA, c.Z_SUP - 9, c.Z_PCB, c.Z_PCB, txt=num(c.POT_TIP))
    v.cotav(c.Z_SUP, ez, 44, 40, 40)
    v.nota(c.Y_PUNTA + 10, ez + 2, 6, 29.5, "eje del potenciómetro Ø6", ha="left")
    v.nota(c.Y_PUNTA + c.EJE_POT_LIBRE + 2, ez + 6.4, 33, 31, "rosca M7 y tuerca")
    v.nota(c.Y_PUNTA + c.EJE_POT_LIBRE + 10, ez - 8, 40, 6, "cuerpo del potenciómetro")
    v.nota(c.Y_PROL1 - 2, ez - c.PROL_D / 2, 26, 1.5, f"el eje entra {num(c.ENGANCHE)} mm (hasta 10,5)")
    v.nota(1.2, ez - c.AG_PERILLA_D / 2 - 0.5, -24, 4, "agujero Ø12 en el frente")
    v.nota(c.Y_PUNTA + 2, c.Z_SUP + 0.5, -24, -1, f"la placa sigue {num(c.POT_TIP)} mm más allá del eje")
    textos(fr, 272, 140, "MONTAJE", [
        "1. Girar el potenciómetro todo a la",
        "   izquierda (mínimo).",
        "2. Meter la perilla por el agujero",
        "   del frente con la marca apuntando",
        "   a MIN y empujarla sobre el eje",
        "   hasta que quede a 1 mm del frente",
        "   (el eje entra unos 8 mm).",
        "3. Si queda floja: una gota de",
        "   cianoacrilato en el eje (no en el",
        "   frente). Si no entra: AGUJ_PER = 6,2.",
        "Imprimir con el frente de la perilla",
        "  sobre la cama, relleno 100 %.",
    ])
    guardar(pdf, fig, "hoja3_perilla.png")


# ======================================================================================
#  HOJA 4 · BASE Y SOPORTE DEL MOTOR
# ======================================================================================
def hoja_base(pdf):
    fig, fr = hoja("Base y soporte del motor", 4, TOTAL, "1:2 (soporte 1:1)", f"Medidas en mm · PLA · motor Ø{c.fmt(D)} (D_MOTOR)")
    bx, by = c.BASE_X, c.BASE_Y
    cx, cy = c.CAJA_EN_BASE
    xm, ze = c.motor_x(), c.z_eje_motor(D)
    ag = c.agujeros_abrazadera(D)
    # ---------------- base, vista superior 1:2
    v = Vista(fig, 22, 150, 180, 128, bx / 2, by / 2, 0.5, "BASE · VISTA SUPERIOR (1:2)", fr)
    vista(v, BASE, "z", 0, c.BASE_T + 1.3, paso=0.3)
    for x, y in ((8, 8), (c.OUT - 8, 8), (8, c.OUT - 8), (c.OUT - 8, c.OUT - 8)):
        v.circulo(cx + x, cy + y, c.CABEZA_M3_D / 2, lw=THIN, ls="--")
    for x, y in ag:
        v.circulo(x, y, c.TUERCA_M3_EC / math.sqrt(3), lw=THIN, ls="--")
    v.cotah(0, bx, by + 14, by, by)
    v.cotav(0, by, -14, 0, 0)
    v.cotah(0, cx, -10, 0, 0)
    v.cotav(0, cy, bx + 12, bx, bx)
    v.cotah(cx, cx + c.OUT, cy + c.OUT + 22, cy + c.OUT, cy + c.OUT, txt="109 (caja)")
    v.cotah(0, ag[0][0], -22, 0, 0)
    v.cotah(ag[0][0], ag[1][0], ag[0][1] + 22, ag[0][1], ag[0][1])
    v.cotav(0, ag[0][1], bx + 24, ag[1][0], ag[1][0])
    v.nota(cx + 8, cy + 8, cx + 22, cy + 30, "4× Ø3,4 · cabeza Ø6,5 × 2,6 abajo\n(M3 × 8 a la caja)", ha="left")
    v.nota(ag[1][0], ag[1][1], bx - 10, -16, "2× Ø3,4 · tuerca M3 abajo")
    v.nota(cx + c.OUT + 1.2, cy + 60, cx + 30, cy + 66, "marco guía 1,2 de alto", ha="left")
    v.nota(bx - 12, by - 12, bx + 6, by + 6, "4 patas de goma Ø10\n(rebaje 1 mm abajo)")
    # ---------------- soporte, vista frontal 1:1
    v = Vista(fig, 212, 150, 120, 128, xm, (ze + c.BASE_T) / 2 + 4, 1.0, "SOPORTE · VISTA FRONTAL (1:1)", fr)
    m = BASE.trim_by_plane((1, 0, 0), xm - 45).trim_by_plane((-1, 0, 0), -(xm + 45))
    vista(v, m + CUNA + FLEJE, "y", c.BASE_Y, c.abr_y() - 10, paso=0.4)
    v.circulo(xm, ze, D / 2, **{k: FANT[k] for k in ("lw", "ec", "fc", "z")})
    v.cruz(xm, ze, D / 2 + 6)
    v.cotav(c.BASE_T, ze, xm - D / 2 - 18, xm - D / 2 - 10, xm - D / 2 - 10)
    v.cotav(0, c.BASE_T, xm + 40, xm + 30, xm + 30)
    v.cotah(ag[0][0], ag[1][0], ze + c.oreja_t(D) + 6, ze + c.oreja_t(D), ze + c.oreja_t(D))
    w = D / 2 + c.ABR_HOLG + c.ABR_OREJA + 0.5
    v.cotah(xm - w, xm + w, -8, 0, 0)
    v.cotav(ze - c.ABR_APRIETE, ze, xm + w + 6, xm + w, xm + w, d=1)
    v.diam(xm, ze, D / 2 + c.ABR_HOLG, 128, 18, f"Ø{c.fmt(D + 2 * c.ABR_HOLG)}")
    v.nota(xm + w - 2, ze - 8, xm + 22, ze - 20, "cuna")
    v.nota(xm + 6, ze + D / 2 + c.ABR_HOLG + c.ABR_T - 0.5, xm + 18, ze + D / 2 + 12, "fleje (espesor 4)")
    # ---------------- disco 1:1
    v = Vista(fig, 340, 190, 66, 88, xm, ze, 1.0, "DISCO (1:1)", fr)
    vista(v, DISCO, "y", c.MOTOR_FRENTE_Y, c.MOTOR_FRENTE_Y - 12, paso=0.3)
    v.cruz(xm, ze, 22)
    v.diam(xm, ze, c.DISCO_D / 2, 230, 6, "Ø36")
    v.nota(xm, ze - 2.2, xm + 6, ze - 27, "eje Ø6,1 con plano\na 5,5 (EJE_MOTOR_PLANO)")
    # ---------------- vista lateral del soporte (corte por el eje del motor)
    v = Vista(fig, 22, 58, 200, 78, 50, 21, 1.0, "CORTE E-E POR EL EJE DEL MOTOR (1:1)", fr)
    m = BASE.trim_by_plane((1, 0, 0), xm - 60).trim_by_plane((-1, 0, 0), -(xm + 60))
    seccion(v, c_yz(m + CUNA + FLEJE + DISCO, xm))
    v.poligonos(c_yz(MOTOR + EJE_M, xm), **FANT)
    v.cotah(c.MOTOR_FRENTE_Y, c.abr_y() - c.ABR_ANCHO / 2, ze + D / 2 + 7, ze + D / 2, ze + D / 2 + c.ABR_T)
    v.cotah(c.abr_y() - c.ABR_ANCHO / 2, c.abr_y() + c.ABR_ANCHO / 2, ze + D / 2 + 7, ze + D / 2 + c.ABR_T, ze + D / 2 + c.ABR_T)
    v.cotah(c.MOTOR_FRENTE_Y - 2 - c.DISCO_CUBO_L, c.MOTOR_FRENTE_Y - 2, -8, ze - 6, ze - 6)
    v.cotah(0, c.MOTOR_FRENTE_Y, -14, 0, 0)
    v.cotav(0, ze, -8, 0, 0)
    v.nota(c.MOTOR_FRENTE_Y + 40, ze + D / 2, c.MOTOR_FRENTE_Y + 58, ze + D / 2 + 10, f"motor Ø{c.fmt(D)} (fantasma)")
    # ---------------- tabla de variantes
    fr.text(236, 132, "ABRAZADERAS GENERADAS (variantes/motor_D…)", fontsize=9, weight="bold")
    fil = [("Ø motor", "Motor típico", "Eje sobre la base", "Tornillos")]
    tip = {24.4: "RS-370", 27.7: "RS-380 / 385", 35.8: "RS-540 / 550", 37.0: "motorreductor 37 mm", 42.0: "RS-775"}
    for d in c.MOTORES_VARIANTES:
        L, _ = c.tornillos_abrazadera(d)
        fil.append((c.fmt(d), tip.get(d, ""), num(c.z_eje_motor(d) - c.BASE_T), f"2 × M3 × {L} + tuerca"))
    xs = (236, 254, 290, 324)
    for i, f in enumerate(fil):
        for x, t in zip(xs, f):
            fr.text(x, 125 - i * 5.2, t, fontsize=7.2, weight="bold" if i == 0 else "normal")
    fr.plot([236, 400], [122.6, 122.6], lw=0.5, color=INK)
    textos(fr, 236, 86, "NOTAS", [
        "Otro motor: python3 caja_m4.py <diámetro>",
        "Base: plana sobre la cama. Cuna: base sobre la cama.",
        "Fleje: de costado (el arco sobre la cama), sin soportes.",
        "Disco: la cara grande sobre la cama.",
    ], dy=4.4)
    guardar(pdf, fig, "hoja4_base_y_motor.png")


# ======================================================================================
#  HOJA 5 · CONJUNTO Y LISTA DE PIEZAS
# ======================================================================================
def hoja_conjunto(pdf):
    fig, fr = hoja("Conjunto y lista de piezas", 5, TOTAL, "1:2")
    cb = c.en_base
    caja, tapa, per = cb(CAJA), cb(TAPA), cb(PER)
    todo = BASE + caja + tapa + per + CUNA + FLEJE + DISCO
    bx, by = c.BASE_X, c.BASE_Y
    xm, ze = c.motor_x(), c.z_eje_motor(D)
    # ---------------- superior
    v = Vista(fig, 22, 150, 190, 128, bx / 2, by / 2 - 6, 0.5, "VISTA SUPERIOR", fr)
    vista(v, todo + MOTOR + EJE_M, "z", 0, c.BASE_T + c.Z_TAPA_SUP + 0.2, paso=0.6)
    v.cotah(0, bx, by + 12, by, by)
    v.cotav(-16, by, -12, 0, 0)
    # ---------------- frontal
    v = Vista(fig, 22, 60, 190, 68, bx / 2, 28, 0.5, "VISTA FRONTAL", fr)
    vista(v, todo + MOTOR + EJE_M, "y", by + 1, -17, paso=0.6)
    v.cotav(0, c.BASE_T + c.Z_TAPA_SUP, -12, 0, 0)
    v.cotah(0, bx, -10, 0, 0)
    # globos
    glob = [(1, (c.CAJA_EN_BASE[0] + 6, c.BASE_T + 12)), (2, (c.CAJA_EN_BASE[0] + 30, c.BASE_T + c.Z_TAPA_SUP - 1.5)),
            (3, (c.CAJA_EN_BASE[0] + c.EJE_X + 8, c.BASE_T + c.EJE_Z + 8)), (4, (190, c.BASE_T - 2.5)),
            (5, (xm - D / 2 - 6, c.BASE_T + 8)), (6, (xm + D / 2 + 3, ze + 3)), (7, (xm + 10, ze + 14))]
    for n, (x, z) in glob:
        tx, tz = x + (14 if n in (4, 6, 7) else -10), z + 14
        v.ax.annotate("", xy=(x, z), xytext=(tx, tz), arrowprops=dict(arrowstyle="-", lw=THIN, color=INK), zorder=6)
        v.circulo(tx, tz, v.p(3.2), fc="white", z=7)
        v.ax.text(tx, tz, str(n), fontsize=8, weight="bold", ha="center", va="center", zorder=9)
    # ---------------- tabla de piezas
    x0, y0 = 228, 276
    fr.text(x0, y0, "PIEZAS IMPRESAS (impresion/)", fontsize=9, weight="bold")
    filas = [("N.º", "Pieza", "Medidas", "PLA", "Relleno")]
    for n, nom, m, rel in ((1, "Caja", c.make_caja(), "25 %"), (2, "Tapa con guías de luz", c.al_piso(TAPA.rotate((180, 0, 0))), "25 %"),
                           (3, "Perilla con prolongador", c.perilla_impresion(PER), "100 %"), (4, "Base", BASE, "20 %"),
                           (5, "Cuna de la abrazadera", c.al_piso(CUNA), "40 %"), (6, "Fleje de la abrazadera", c.fleje_impresion(FLEJE), "60 %"),
                           (7, "Disco indicador", c.disco_impresion(DISCO), "100 %")):
        b = m.bounding_box()
        filas.append((str(n), nom, f"{num(b[3] - b[0])} × {num(b[4] - b[1])} × {num(b[5] - b[2])}",
                      f"{m.volume() / 1000 * 1.24:.0f} g*", rel))
    xs = (x0, x0 + 9, x0 + 52, x0 + 100, x0 + 118)
    for i, f in enumerate(filas):
        for x, t in zip(xs, f):
            fr.text(x, y0 - 7 - i * 5.2, t, fontsize=7.2, weight="bold" if i == 0 else "normal")
    fr.plot([x0, 405], [y0 - 9.6, y0 - 9.6], lw=0.5, color=INK)
    fr.text(x0, y0 - 7 - len(filas) * 5.2, "* masa maciza (100 %); con el relleno indicado pesa menos.", fontsize=6.5, color="#555")
    L, _ = c.tornillos_tapa()
    Lb, _ = c.tornillos_base()
    La, _ = c.tornillos_abrazadera(D)
    y1 = y0 - 62
    fr.text(x0, y1, "TORNILLERÍA Y OTROS", fontsize=9, weight="bold")
    otros = [("4", f"Tornillo M3 × {L} (cabeza redonda o allen)", "tapa → columnas → placa → caja"),
             ("4", f"Tornillo M3 × {Lb}", "base → caja (desde abajo)"),
             ("2", f"Tornillo M3 × {La} + 2 tuercas M3", "fleje → cuna → base"),
             ("4", "Patas de goma autoadhesivas Ø10", "debajo de la base"),
             ("—", "Broca de 3,2 mm", "4 agujeros de la placa (hoja 6)")]
    for i, (a, b2, cc) in enumerate(otros):
        fr.text(x0, y1 - 7 - i * 5.2, a, fontsize=7.2)
        fr.text(x0 + 9, y1 - 7 - i * 5.2, b2, fontsize=7.2)
        fr.text(x0 + 88, y1 - 7 - i * 5.2, cc, fontsize=7.2, color="#444")
    textos(fr, x0, y1 - 42, "ARMADO", [
        "1. Perforar la placa (hoja 6) y atornillar la caja a la base (4 × M3 × 8).",
        "2. Apoyar la placa en las columnas; pasar los cables por las ventanas.",
        "3. Tapa encima: las guías bajan sobre los LED; 4 × M3 × 40 hasta el piso.",
        "4. Perilla: potenciómetro al mínimo, marca en MIN, empujar sobre el eje.",
        "5. Motor en la cuna, fleje y 2 × M3 con tuerca; disco a presión en el eje.",
    ], dy=4.4)
    guardar(pdf, fig, "hoja5_conjunto.png")


# ======================================================================================
#  HOJA 6 · PLACA: PLANTILLA DE PERFORACIÓN Y ALTURAS
# ======================================================================================
def hoja_placa(pdf):
    fig, fr = hoja("Placa: plantilla de perforación", 6, TOTAL, "1:1",
                   "IMPRIMIR AL 100 % (sin «ajustar a página»): el cuadrado mide 100 × 100")
    v = Vista(fig, 22, 130, 150, 150, 50, 50, 1.0, "PLACA VISTA DESDE ARRIBA (lado componentes)", fr)
    v.rect(0, 0, 100, 100, lw=1.2, fc="#f6eedc")
    v.rect(7.5, 2.5, 85, 95, lw=THIN, ls="--")
    for x, y in c.AGUJEROS:
        v.circulo(x, y, c.AG_PLACA_D / 2, fc="white", lw=VIS)
        v.cruz(x, y, 6)
    for i, (x, y) in enumerate(c.LEDS):
        v.circulo(x, y, 2.5, lw=THIN, ec="#999")
        v.texto(x, y + 5, ["V", "V", "A", "A", "R"][i], fs=6, c="#888")
    v.circulo(*c.LED_PWM, 2.5, lw=THIN, ec="#999")
    v.rect(c.POT_X - 3, c.POT_TIP, 6, c.EJE_POT_LIBRE, lw=THIN, ec="#999")
    v.circulo(c.POT_X, c.POT_TIP + c.EJE_POT_LIBRE + 6 + 4.5, 8.5, lw=THIN, ec="#999")
    for (x, y), lado in ((c.J1, -1), (c.J2, 1)):
        v.rect(x - 3.9, y - 5.1, 7.8, 10.2, lw=THIN, ec="#999")
    v.cotah(0, 100, 106, 100, 100)
    v.cotav(0, 100, -8, 0, 0)
    v.cotah(0, c.AGUJEROS[0][0], -6, 0, 0)
    v.cotah(0, c.AGUJEROS[1][0], -12, 0, 0)
    v.cotav(0, c.AGUJEROS[0][1], 106, 100, 100)
    v.cotav(0, c.AGUJEROS[2][1], 112, 100, 100)
    v.cotah(0, c.POT_X, 19, c.POT_TIP, c.POT_TIP)
    v.cotav(0, c.POT_TIP, c.POT_X + 8, c.POT_X + 3, c.POT_X + 3)
    v.nota(c.AGUJEROS[3][0], c.AGUJEROS[3][1], 104, 108, "4× Ø3,2 en las marcas\nde las esquinas del cobre")
    v.nota(c.POT_X + 0.5, c.POT_TIP + 1, 60, 11, "punta del eje del potenciómetro", ha="left")
    v.nota(80, 2.5, 66, -6.5, "cobre 85 × 95 (línea de puntos)", ha="left")
    v.texto(50, -21, "frente (perilla)", fs=7, c="#555")
    # ---------------- alturas
    v = Vista(fig, 190, 150, 120, 120, 50, 22, 1.0, "ALTURAS DENTRO DE LA CAJA", fr)
    zp, zs = c.Z_PCB, c.Z_SUP
    v.rect(0, 0, 100, c.T_PISO, fc=GRIS2)
    v.rect(10, c.T_PISO, 8, c.STAND, fc=GRIS2)
    v.rect(82, c.T_PISO, 8, c.STAND, fc=GRIS2)
    v.rect(0, zp, 100, c.PCB_T, fc="#e9d6a8")
    v.rect(0, c.Z_TAPA, 100, c.T_TAPA, fc=GRIS2)
    v.rect(10.5, zs + c.COL_LUZ, 7, c.Z_TAPA - zs - c.COL_LUZ, fc=GRIS2)
    v.rect(82.5, zs + c.COL_LUZ, 7, c.Z_TAPA - zs - c.COL_LUZ, fc=GRIS2)
    v.rect(40, zs, 8, c.H_COMP, lw=THIN, ls="--")
    v.rect(60 - 2.5, zs, 5, c.H_LED, fc="#bfe8c4", lw=THIN)
    v.rect(60 - 4.2, c.Z_TUBO, 8.4, c.Z_TAPA - c.Z_TUBO, fc=GRIS2)
    v.rect(60 - 3.2, c.Z_TUBO, 6.4, c.Z_TAPA_SUP - c.Z_TUBO, fc="white", lw=0, ec="white", z=3)
    v.linea([56.8, 56.8], [c.Z_TUBO, c.Z_TAPA_SUP], z=4); v.linea([63.2, 63.2], [c.Z_TUBO, c.Z_TAPA_SUP], z=4)
    v.cotav(0, c.T_PISO, -6, 0, 0)
    v.cotav(c.T_PISO, zp, -6, 10, 10)
    v.cotav(zp, zs, -14, 0, 0, d=1)
    v.cotav(zs, zs + c.H_COMP, 36, 40, 40)
    v.cotav(zs + c.H_COMP, c.Z_TAPA, 36, 40, 40)
    v.cotav(zs, zs + c.H_LED, 52, 57.5, 57.5, d=1)
    v.cotav(zs, c.Z_TUBO, 70, 64.2, 64.2)
    v.cotav(c.Z_TAPA, c.Z_TAPA_SUP, 106, 100, 100)
    v.cotav(0, c.Z_TAPA_SUP, 114, 100, 100)
    v.texto(44, zs + c.H_COMP / 2, "componente\nmás alto", fs=6, rot=90)
    v.texto(14, c.T_PISO + c.STAND / 2, "columna", fs=5.5)
    textos(fr, 196, 120, "CÓMO SE USA", [
        "1. Imprimir esta hoja al 100 % y medir el cuadrado (100 mm).",
        "2. Recortar el cuadrado y apoyarlo sobre la placa del lado de los componentes,",
        "   al ras de los bordes. Marcar con un punzón el centro de las 4 cruces.",
        "   (Coinciden con las marcas que dejó el ácido en las esquinas del cobre.)",
        "3. Perforar Ø3,2 (o 3 mm). Sin tocar pistas: el cobre tiene un hueco en cada esquina.",
        "",
        "Si los agujeros quedan en otro lugar: cambiar AGUJEROS en caja_m4.py",
        "(coordenadas de la placa, origen en la esquina frontal izquierda) y regenerar.",
        "Lo mismo para el potenciómetro (POT_X, POT_TIP, POT_AX_H) y los LED (H_LED).",
    ], dy=4.6)
    # regla de control
    rx, ry = 196, 66
    fr.plot([rx, rx + 50], [ry, ry], lw=0.6, color=INK)
    for i in range(51):
        L = 3 if i % 10 == 0 else (2 if i % 5 == 0 else 1.2)
        fr.plot([rx + i, rx + i], [ry, ry + L], lw=0.3, color=INK)
        if i % 10 == 0:
            fr.text(rx + i, ry + 4.5, str(i), fontsize=6, ha="center")
    fr.text(rx, ry - 4.5, "Regla de control: 50 mm", fontsize=7.2, weight="bold")
    guardar(pdf, fig, "hoja6_placa.png")


def main():
    path = OUT + "Planos_Caja_PWM.pdf"
    with PdfPages(path) as pdf:
        hoja_caja(pdf)
        hoja_tapa(pdf)
        hoja_perilla(pdf)
        hoja_base(pdf)
        hoja_conjunto(pdf)
        hoja_placa(pdf)
    print("ok", path)


if __name__ == "__main__":
    main()
