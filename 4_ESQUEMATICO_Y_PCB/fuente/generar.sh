#!/bin/sh
# Regenera el proyecto KiCad (esquemático + placa) y la carpeta de entrega para CircuitMaker.
# Requiere KiCad 7 (kicad-cli y el módulo pcbnew de Python) y: pip install pymupdf shapely scikit-image scipy matplotlib
set -e
cd "$(dirname "$0")"
mkdir -p proyecto
python3 cobre.py            # cobre de la máscara v4 (PDF) -> cobre_v4.pkl
python3 pistas.py           # pistas (eje + ancho) de cada isla de cobre -> pistas_v4.pkl
python3 serigrafia.py       # serigrafía v4 -> serigrafia_v4.pkl
python3 esquematico.py      # esquemático -> proyecto/PWM_Motor_LED.kicad_sch
kicad-cli sch export netlist -o proyecto/red.net proyecto/PWM_Motor_LED.kicad_sch
python3 verificar_red.py    # el esquemático y la placa tienen que dar 0 diferencias
python3 placa.py            # placa -> proyecto/PWM_Motor_LED.kicad_pcb (+ huellas y relleno de masa)
python3 exportar.py         # entrega/PWM_Motor_LED (KiCad 6, PDF, Gerber, BOM, imágenes) + .zip
