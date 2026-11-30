#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Arma las escenas de los renders (GLB + vistas.json). Después: node render.mjs
Uso: python3 escenas.py   (crea la carpeta build/ al lado de este archivo)"""
import os
import sys
import json
import math
import numpy as np
import trimesh
from trimesh.visual.material import PBRMaterial

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, ".."))
import caja_m4 as c                                    # noqa: E402
from manifold3d import Manifold                        # noqa: E402

BUILD = os.path.join(AQUI, "build")
os.makedirs(BUILD, exist_ok=True)

COL = {
    "pla": (52, 56, 62), "pla2": (78, 83, 90), "naranja": (222, 120, 28), "placa": (196, 160, 98),
    "cobre": (184, 115, 70), "verde": (40, 200, 70), "amarillo": (245, 200, 30), "rojo": (230, 40, 35),
    "negro": (25, 25, 28), "azul": (30, 90, 200), "metal": (185, 188, 195), "electro": (35, 45, 90),
    "resist": (215, 190, 150), "marron": (140, 80, 50), "motor": (160, 165, 172), "disip": (120, 125, 130),
}

# resistencias y diodos chicos (coordenadas de la placa, extremos de cada componente)
AXIALES = [((57.4, 44.0), (57.4, 33.8)), ((45.6, 53.6), (55.8, 53.6)), ((45.6, 49.6), (55.8, 49.6)),
           ((76.0, 25.6), (65.8, 25.6)), ((21.0, 59.5), (31.2, 59.5))]
for x in (30.5, 42.0, 53.5, 65.0, 76.5):
    AXIALES.append(((x, 91.8), (x, 84.2)))
for x in (33.7, 45.2, 56.7, 68.2, 79.7):
    AXIALES += [((x, 74.5), (x, 66.9)), ((x + 5.1, 75.0), (x + 5.1, 67.4))]
DIODOS = [((57.4, 29.4), (57.4, 21.8)), ((61.5, 29.4), (61.5, 21.8))]
CERAMICOS = [(45.25, 44.2), (38.55, 25.6), (35.85, 34.9)]


def axial(p0, p1, r, col):
    (x0, y0), (x1, y1) = c.P(*p0), c.P(*p1)
    L = math.hypot(x1 - x0, y1 - y0)
    m = Manifold.cylinder(L * 0.62, r, r, 24).rotate((0, 90, 0)).translate((-L * 0.31, 0, 0))
    ang = math.degrees(math.atan2(y1 - y0, x1 - x0))
    return m.rotate((0, 0, ang)).translate(((x0 + x1) / 2, (y0 + y1) / 2, c.Z_SUP + r + 0.4)), col


def componentes():
    """lista (manifold, color) con los componentes en coordenadas de la caja"""
    g = c.componentes_ghost()
    out = []
    colores = {"eje del potenciómetro": "metal", "rosca y tuerca M7": "metal", "cuerpo del potenciómetro": "metal",
               "Q1 IRFZ44N": "negro", "J1 bornera 12 V": "azul", "J2 bornera motor": "azul",
               "C1 electrolítico": "electro", "C5 electrolítico": "electro", "F1 fusible": "marron",
               "U1 NE555": "negro", "D1 1N5822": "negro", "D4 1N5822": "negro"}
    for i, col in enumerate(c.LED_COL):
        colores[f"LED {i + 1}"] = col
    colores["LED PWM"] = "amarillo"
    for k, v in g.items():
        if k == "zona del disipador":
            continue
        if k.startswith("Q") and "TO-92" in k:
            colores[k] = "negro"
        out.append((v, colores.get(k, "negro")))
    for p0, p1 in AXIALES:
        out.append(axial(p0, p1, 1.25, "resist"))
    for p0, p1 in DIODOS:
        out.append(axial(p0, p1, 0.95, "marron"))
    for x, y in CERAMICOS:
        X, Y = c.P(x, y)
        out.append((Manifold.cylinder(1.6, 2.6, 2.6, 24).rotate((90, 0, 0)).translate((X, Y + 0.8, c.Z_SUP + 4.0)), "naranja"))
    return out


def piezas(D=c.D_MOTOR):
    caja, tapa, perilla = c.make_caja(), c.make_tapa(), c.make_perilla()
    mot, eje = c.motor_ghost(D)
    return dict(caja=caja, tapa=tapa, perilla=perilla, placa=c.placa_ghost(), base=c.make_base(D),
                cuna=c.make_cuna(D), fleje=c.make_fleje(D), disco=c.make_disco(D), motor=mot, eje=eje)


def tornillos_tapa():
    L, zp = c.tornillos_tapa()
    out = []
    for x, y in c.AGUJEROS:
        X, Y = c.P(x, y)
        out.append(c.tornillo_ghost(X, Y, c.Z_TAPA_SUP, L))
    return out


def glb(nombre, items):
    """items: lista de (manifold, color, opacidad)"""
    sc = trimesh.Scene()
    for i, it in enumerate(items):
        m, col = it[0], it[1]
        op = it[2] if len(it) > 2 else 1.0
        if m.is_empty():
            continue
        t = c.to_tm(m)
        rgb = COL[col] if isinstance(col, str) else col
        mat = PBRMaterial(baseColorFactor=[rgb[0] / 255, rgb[1] / 255, rgb[2] / 255, op],
                          metallicFactor=0.35 if col in ("metal", "motor") else 0.0,
                          roughnessFactor=0.45 if col in ("metal", "motor") else 0.75,
                          alphaMode="BLEND" if op < 1 else "OPAQUE")
        t.visual = trimesh.visual.TextureVisuals(material=mat)
        sc.add_geometry(t, node_name=f"n{i}", geom_name=f"g{i}")
    sc.export(os.path.join(BUILD, nombre + ".glb"))
    return nombre + ".glb"


def B(p):
    """caja -> base (para etiquetas)"""
    return [p[0] + c.CAJA_EN_BASE[0], p[1] + c.CAJA_EN_BASE[1], p[2] + c.BASE_T]


def main():
    pz = piezas()
    comp = componentes()
    cb = c.en_base
    vistas = []
    tor = tornillos_tapa()

    # ------------------------------------------------ 01 conjunto
    todo = [(pz["base"], "pla2"), (cb(pz["caja"]), "pla"), (cb(pz["tapa"]), "pla"), (cb(pz["perilla"]), "naranja"),
            (pz["cuna"], "pla2"), (pz["fleje"], "pla2"), (pz["disco"], "naranja"), (pz["motor"], "motor"),
            (pz["eje"], "metal")] + [(cb(t), "metal") for t in tor]
    f = glb("conjunto", todo)
    ex, ez = c.EJE_X, c.EJE_Z
    xm, ze = c.motor_x(), c.z_eje_motor(c.D_MOTOR)
    lab_conj = [
        ("Perilla con prolongador", B([ex, -8, ez + 13])),
        ("Escala MIN–MAX grabada", B([ex - 17, 0, 6])),
        ("Guías de luz de los 5 LED", B([c.X0 + 56.7, c.X0 + 85.75, c.Z_TAPA_SUP])),
        ("Ventilación del MOSFET", B([c.X0 + 74.4, c.X0 + 16, c.Z_TAPA_SUP])),
        ("Entrada 12 V (bornera J1)", B([0, c.X0 + c.J1[1], c.Z_SUP + 4])),
        ("Abrazadera del motor", [xm + c.D_MOTOR / 2 + 6, c.abr_y(), ze + 2]),
        ("Disco indicador de giro", [xm, c.MOTOR_FRENTE_Y - 10, ze + c.DISCO_D / 2]),
        ("4 tornillos M3 × 40", B([c.X0 + 88.5, c.X0 + 93.5, c.Z_TAPA_SUP + 2])),
    ]
    vistas.append(dict(out="01_vista_general.png", glb=f, cam=[-85, -215, 170], target=[105, 62, 22], fov=30,
                       labels=lab_conj, size=[1800, 1250]))
    vistas.append(dict(out="panel_conjunto.png", glb=f, cam=[-95, -230, 210], target=[105, 70, 15], fov=30,
                       labels=lab_conj[:7], size=[1400, 1000]))

    # ------------------------------------------------ 02 caja abierta con la placa (tapa levantada)
    dz = 45
    abierta = [(pz["caja"], "pla"), (pz["placa"], "placa"), (pz["perilla"], "naranja"),
               (pz["tapa"].translate((0, 0, dz)), "pla", 0.92)] + [(m, col) for m, col in comp] + \
              [(t.translate((0, 0, dz + 10)), "metal") for t in tor]
    f = glb("abierta", abierta)
    lab = [
        ("Ventana del cable de 12 V", [0, c.X0 + c.J1[1], c.Z_SUP + 3]),
        ("Prolongador sobre el eje del potenciómetro", [ex, c.Y_PUNTA + 4, ez + 5]),
        (f"Guías de luz (bajan hasta {c.fmt(c.TUBO_LUZ)} mm de los LED)", [c.X0 + 45.2, c.X0 + 85.75, c.Z_TUBO + dz]),
        ("Columnas de la tapa (aprietan la placa)", [c.X0 + 88.5, c.X0 + 93.5, c.Z_SUP + 6 + dz]),
        ("Reborde de centrado", [c.T + 2, 60, c.Z_TAPA - 1 + dz]),
    ]
    vistas.append(dict(out="02_caja_abierta.png", glb=f, cam=[-120, -150, 190], target=[55, 55, 38], fov=32,
                       labels=lab, size=[1800, 1300]))

    # ------------------------------------------------ 03 corte por el eje de la perilla (plano x = EJE_X)
    def corte_x(m, x):
        return m.trim_by_plane((1, 0, 0), x)
    cx = ex
    items = [(corte_x(pz["caja"], cx), "pla"), (corte_x(pz["tapa"], cx), "pla"), (corte_x(pz["placa"], cx), "placa"),
             (corte_x(pz["perilla"], cx), "naranja")]
    g = c.componentes_ghost()
    for k in ("eje del potenciómetro", "rosca y tuerca M7", "cuerpo del potenciómetro"):
        items.append((corte_x(g[k], cx), "metal"))
    for m, col in comp:
        b = m.bounding_box()
        if b[3] > cx:
            items.append((corte_x(m, cx), col))
    f = glb("corte_perilla", items)
    lab = [
        ("Prolongador Ø10", [cx, 3, ez + c.PROL_D / 2]),
        ("Agujero Ø6,1: el eje entra 8 mm", [cx, c.Y_PUNTA + 4, ez - 3]),
        ("Agujero del frente Ø12 (1 mm de juego)", [cx, c.T / 2, ez - 6]),
        (f"Punta del eje a {c.fmt(c.POT_TIP)} mm del borde de la placa", [cx, c.Y_PUNTA, ez + 3]),
        ("Placa 100 × 100", [cx, 60, c.Z_SUP]),
        ("Perilla Ø26", [cx, -8, ez + 13]),
    ]
    vistas.append(dict(out="03_corte_perilla.png", glb=f, cam=[cx - 230, -70, 75], target=[cx, 22, 19], fov=24,
                       labels=lab, size=[1800, 1100]))

    # ------------------------------------------------ 04 corte por la fila de LED (plano y)
    cy = c.X0 + c.LEDS[0][1]
    def corte_y(m, y):
        return m.trim_by_plane((0, 1, 0), y)
    items = [(corte_y(pz["caja"], cy), "pla"), (corte_y(pz["tapa"], cy), "pla"), (corte_y(pz["placa"], cy), "placa")]
    for m, col in comp:
        if m.bounding_box()[4] > cy:
            items.append((corte_y(m, cy), col))
    f = glb("corte_led", items)
    lab = [
        ("Guía de luz Ø8,4 / Ø6,4", [c.X0 + 56.7 + 3.6, cy, c.Z_TUBO + 6]),
        ("Boca abocinada Ø7,6", [c.X0 + 68.2 + 3.4, cy, c.Z_TUBO + 0.5]),
        (f"LED (punta a {c.fmt(c.H_LED)} mm de la placa)", [c.X0 + 79.7, cy, c.Z_SUP + c.H_LED - 1.5]),
        ("Ventana en la tapa (con chaflán)", [c.X0 + 33.7 + 3.2, cy, c.Z_TAPA_SUP]),
        ("Columna de la tapa + tornillo M3", [c.X0 + 88.5, c.X0 + 93.5, c.Z_SUP + 12]),
    ]
    vistas.append(dict(out="04_corte_guias_de_luz.png", glb=f, cam=[45, -95, 70], target=[58, cy, 20], fov=34,
                       labels=lab, size=[1800, 1100]))

    # ------------------------------------------------ 05 tapa desde abajo
    t = pz["tapa"]
    f = glb("tapa_abajo", [(t, "pla")])
    lab = [
        ("6 guías de luz (5 LED + LED del PWM)", [c.X0 + 68.2, c.X0 + 85.75, c.Z_TUBO]),
        ("4 columnas Ø7 con paso M3", [c.X0 + 11.5, c.X0 + 6.5, c.Z_SUP + 0.2]),
        ("Reborde que entra en la caja", [c.OUT - c.T - 1, 50, c.Z_TAPA - c.LABIO_H]),
        ("Ranuras de ventilación", [c.X0 + 74.4, c.X0 + 21, c.Z_TAPA]),
    ]
    vistas.append(dict(out="05_tapa_desde_abajo.png", glb=f, cam=[-45, -95, -55], target=[55, 55, 30], fov=40,
                       labels=lab, size=[1600, 1100]))

    # ------------------------------------------------ 06 perilla
    f = glb("perilla", [(pz["perilla"], "naranja")])
    lab = [
        ("Marca (ranura) en el frente", [ex, -c.PER_SEP - c.PER_L, ez + 8]),
        ("20 estrías", [ex + c.PER_D / 2, -8, ez]),
        ("Agarre Ø26 × 14", [ex + 9, -6, ez + 9]),
        ("Prolongador: entra por el agujero Ø12 del frente", [ex + 4, 14, ez + 3]),
    ]
    vistas.append(dict(out="06_perilla.png", glb=f, cam=[ex + 75, -80, ez + 50], target=[ex, 0, ez], fov=30,
                       labels=lab, size=[1500, 1100]))

    # ------------------------------------------------ 07 soporte del motor
    items = [(pz["base"].trim_by_plane((1, 0, 0), c.CAJA_EN_BASE[0] + c.OUT + 4), "pla2"), (pz["cuna"], "pla2"),
             (pz["fleje"], "naranja"), (pz["disco"], "naranja"), (pz["motor"], "motor"), (pz["eje"], "metal")]
    L, zc = c.tornillos_abrazadera(c.D_MOTOR)
    for x, y in c.agujeros_abrazadera(c.D_MOTOR):
        items.append((c.tornillo_ghost(x, y, zc, L), "metal"))
    f = glb("motor", items)
    s0 = c.agujeros_abrazadera(c.D_MOTOR)
    lab = [
        ("Fleje (se aprieta 0,5 mm)", [xm, c.abr_y() - c.ABR_ANCHO / 2, ze + c.D_MOTOR / 2 + 2]),
        ("Cuna", [xm - c.D_MOTOR / 2 - 6, c.abr_y() - c.ABR_ANCHO / 2, c.BASE_T + 6]),
        (f"2 × M3 × {L} con tuerca abajo", [s0[0][0], s0[0][1], zc + 2]),
        ("Disco indicador (eje Ø6 con plano)", [xm - 12, c.MOTOR_FRENTE_Y - 10, ze + 8]),
        (f"Motor Ø{c.fmt(c.D_MOTOR)} (cambiar D_MOTOR)", [xm, c.MOTOR_FRENTE_Y + 40, ze + c.D_MOTOR / 2]),
    ]
    vistas.append(dict(out="07_soporte_motor.png", glb=f, cam=[xm - 120, -95, 120], target=[xm, 55, 15], fov=32,
                       labels=lab, size=[1600, 1150]))

    # ------------------------------------------------ 08 despiece
    e = 1.0
    items = [(pz["base"], "pla2"),
             (cb(pz["caja"]).translate((0, 0, 30)), "pla"),
             (cb(pz["placa"]).translate((0, 0, 60)), "placa")] + \
            [(cb(m).translate((0, 0, 60)), col) for m, col in comp] + \
            [(cb(pz["tapa"]).translate((0, 0, 105)), "pla"),
             (cb(pz["perilla"]).translate((0, -45, 30)), "naranja"),
             (pz["cuna"], "pla2"), (pz["fleje"].translate((0, 0, 35)), "naranja"),
             (pz["motor"].translate((0, 0, 0)), "motor"), (pz["eje"], "metal"),
             (pz["disco"].translate((0, -30, 0)), "naranja")] + \
            [(cb(t).translate((0, 0, 135)), "metal") for t in tor]
    f = glb("despiece", items)
    lab = [
        ("1 Caja", B([c.OUT * 0.8, 0, 30 + 8])),
        ("2 Tapa", B([c.OUT, 40, 105 + c.Z_TAPA_SUP])),
        ("Placa (100 × 100)", B([c.OUT - 5, 50, 60 + c.Z_SUP])),
        ("3 Perilla", B([ex, -45 - 15, 30 + ez + 13])),
        ("4 Base", [25, 8, c.BASE_T]),
        ("5 Cuna", [xm - c.D_MOTOR / 2 - 6, c.abr_y() - c.ABR_ANCHO / 2, c.BASE_T + 8]),
        ("6 Fleje", [xm, c.abr_y(), 35 + ze + c.D_MOTOR / 2 + 4]),
        ("7 Disco", [xm, c.MOTOR_FRENTE_Y - 40, ze + c.DISCO_D / 2]),
    ]
    vistas.append(dict(out="08_despiece.png", glb=f, cam=[-110, -300, 280], target=[100, 60, 60], fov=30,
                       labels=lab, size=[1800, 1400]))

    # ------------------------------------------------ 09 orientación de impresión
    imp = [
        (c.make_caja(), "pla", "01 Caja (boca arriba)"),
        (c.al_piso(pz["tapa"].rotate((180, 0, 0))), "pla", "02 Tapa (cara de arriba sobre la cama)"),
        (c.perilla_impresion(pz["perilla"]), "naranja", "03 Perilla (frente sobre la cama)"),
        (c.make_base(), "pla2", "04 Base"),
        (c.al_piso(c.make_cuna()), "pla2", "05 Cuna"),
        (c.fleje_impresion(c.make_fleje()), "naranja", "06 Fleje (de costado)"),
        (c.disco_impresion(c.make_disco()), "naranja", "07 Disco (cara grande sobre la cama)"),
    ]
    pos = [(0, 0), (125, 0), (250, 8), (0, 130), (228, 140), (228, 172), (250, 48)]
    items, lab = [], []
    for (m, col, nom), (px, py) in zip(imp, pos):
        b = m.bounding_box()
        mm = m.translate((px - b[0], py - b[1], 0))
        items.append((mm, col))
        bb = mm.bounding_box()
        lab.append((nom, [(bb[0] + bb[3]) / 2, (bb[1] + bb[4]) / 2, bb[5]]))
    f = glb("impresion", items)
    vistas.append(dict(out="09_orientacion_de_impresion.png", glb=f, cam=[150, -230, 330], target=[150, 120, 0], fov=34,
                       labels=lab, size=[1800, 1300]))

    with open(os.path.join(BUILD, "vistas.json"), "w") as fh:
        json.dump(vistas, fh, ensure_ascii=False, indent=1)
    print(f"{len(vistas)} vistas -> {BUILD}")


if __name__ == "__main__":
    main()
