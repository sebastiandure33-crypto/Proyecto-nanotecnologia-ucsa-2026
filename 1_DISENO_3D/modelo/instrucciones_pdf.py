#!/usr/bin/env python3
"""Arma impresion/INSTRUCCIONES_DE_IMPRESION.pdf a partir del .txt y de la imagen de orientación."""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages

AQUI = os.path.dirname(os.path.abspath(__file__))
IMP = os.path.join(AQUI, "..", "impresion")
MM = 1 / 25.4
lineas = open(os.path.join(IMP, "INSTRUCCIONES_DE_IMPRESION.txt"), encoding="utf-8").read().splitlines()

with PdfPages(os.path.join(IMP, "INSTRUCCIONES_DE_IMPRESION.pdf")) as pdf:
    por_hoja = 74
    for k in range(0, len(lineas), por_hoja):
        fig = plt.figure(figsize=(210 * MM, 297 * MM))
        ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 210); ax.set_ylim(0, 297); ax.axis("off")
        y = 284
        for i, t in enumerate(lineas[k:k + por_hoja]):
            titulo = (k + i == 0) or (t[:2].strip() and t[0].isdigit() and t[1] == ".") or t == "RESUMEN"
            ax.text(12, y, t, fontsize=9.5 if k + i == 0 else 7.6, family="DejaVu Sans Mono",
                    weight="bold" if titulo else "normal", va="top")
            y -= 3.65
        pdf.savefig(fig); plt.close(fig)
    im = plt.imread(os.path.join(IMP, "orientacion_de_impresion.png"))
    fig = plt.figure(figsize=(297 * MM, 210 * MM))
    ax = fig.add_axes([0.03, 0.03, 0.94, 0.86]); ax.imshow(im); ax.axis("off")
    fig.text(0.03, 0.94, "Orientación de impresión (así vienen los STL)", fontsize=14, weight="bold")
    pdf.savefig(fig); plt.close(fig)
print("INSTRUCCIONES_DE_IMPRESION.pdf")
