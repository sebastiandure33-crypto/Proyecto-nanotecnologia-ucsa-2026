#!/usr/bin/env python3
"""Arma 00_lamina_ensamble.png con 6 renders (después de node render.mjs)."""
import os
from PIL import Image, ImageDraw, ImageFont, ImageChops

AQUI = os.path.dirname(os.path.abspath(__file__))
IMG = os.path.join(AQUI, "..", "..", "imagenes")
PANELES = [("1 · Vista general", "01_vista_general.png"), ("2 · Caja abierta: placa, guías de luz y columnas", "02_caja_abierta.png"),
           ("3 · Corte por el eje: perilla y prolongador", "03_corte_perilla.png"), ("4 · Corte por la fila de LED", "04_corte_guias_de_luz.png"),
           ("5 · Soporte del motor y disco", "07_soporte_motor.png"), ("6 · Despiece", "08_despiece.png")]
W, H, TOP = 1400, 1000, 110
FB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def recorte(im):
    bg = Image.new(im.mode, im.size, (255, 255, 255))
    b = ImageChops.difference(im.convert("RGB"), bg.convert("RGB")).getbbox()
    return im.crop((max(0, b[0] - 20), max(0, b[1] - 20), min(im.width, b[2] + 20), min(im.height, b[3] + 20)))


hoja = Image.new("RGB", (2 * W, TOP + 3 * H), "white")
d = ImageDraw.Draw(hoja)
d.text((30, 30), "Caja para la placa PWM + indicador de 5 LED · ensamble de referencia (motor Ø37)",
       font=ImageFont.truetype(FB, 46), fill="#111")
for i, (tit, f) in enumerate(PANELES):
    x, y = (i % 2) * W, TOP + (i // 2) * H
    im = recorte(Image.open(os.path.join(IMG, f)))
    k = min((W - 40) / im.width, (H - 90) / im.height)
    im = im.resize((int(im.width * k), int(im.height * k)), Image.LANCZOS)
    hoja.paste(im, (x + (W - im.width) // 2, y + 70 + (H - 70 - im.height) // 2))
    d.rectangle((x, y, x + W - 1, y + H - 1), outline="#bbbbbb", width=3)
    d.text((x + 20, y + 18), tit, font=ImageFont.truetype(FB, 30), fill="#111")
hoja.save(os.path.join(IMG, "00_lamina_ensamble.png"), optimize=True)
print("00_lamina_ensamble.png")
