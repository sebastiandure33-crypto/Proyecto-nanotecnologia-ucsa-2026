# Caja para el control PWM de motor con indicador de 5 LED (UCSA 2026)

Caja impresa en 3D para la placa de 100 × 100 mm del control PWM de motor (NE555 + IRFZ44N) con el indicador de velocidad de 5 LED.

- **Caja** con columnas para la placa, ventanas para los cables de las borneras y una escala MIN–MAX grabada en el frente.
- **Tapa** con 6 guías de luz que bajan hasta los LED. Así se ven desde arriba aunque los transistores estén delante.
- **Perilla con prolongador.** La punta del eje del potenciómetro queda unos 3 mm adentro de la placa, así que la perilla llega desde afuera hasta el eje a través del frente.
- **Base** para la caja y el motor, con una **abrazadera** paramétrica (diámetro del motor) y un **disco** en el eje que muestra el giro.
- Un solo juego de 4 tornillos M3 sujeta la tapa y la placa.
- Todo es paramétrico. El script verifica que nada choque y genera los STL, los planos y los renders.

> **Entrega final: 17/12/2026, 18:30 h.** Ver [indicadores de evaluación](5_ENTREGA/INDICADORES_DE_EVALUACION.md) y [lo que falta](5_ENTREGA/PENDIENTES.md).

![Ensamble de referencia](1_DISENO_3D/imagenes/00_lamina_ensamble.png)

## Contenido

```
1_DISENO_3D/
├── impresion/          Lo que se manda a imprimir (entregar esta carpeta tal cual)
│   ├── 01_caja.stl                 Caja 109 × 109 × 38,1, boca arriba
│   ├── 02_tapa.stl                 Tapa con guías de luz (dada vuelta para imprimir)
│   ├── 03_perilla.stl              Perilla Ø26 con prolongador Ø10 (parada sobre el frente)
│   ├── 04_base.stl                 Base 210 × 140 para la caja y el motor
│   ├── 05_abrazadera_cuna.stl      Cuna del motor (Ø37)
│   ├── 06_abrazadera_fleje.stl     Fleje que aprieta el motor (Ø37)
│   ├── 07_disco_indicador.stl      Disco para el eje del motor (Ø6 con plano)
│   ├── INSTRUCCIONES_DE_IMPRESION.pdf / .txt
│   ├── orientacion_de_impresion.png
│   └── referencia_ensamble.png
├── variantes/          Todo lo que genera el modelo
│   ├── caja.stl, tapa.stl, perilla.stl
│   └── motor_D24_4 / D27_7 / D35_8 / D37 / D42/   base, cuna, fleje y disco para cada motor
├── modelo/
│   ├── caja_m4.py            Modelo paramétrico (genera los STL y verifica choques)
│   ├── COMO_REGENERAR.txt
│   ├── ensamble_3D.glb       Conjunto armado con colores
│   ├── instrucciones_pdf.py  Arma el PDF de impresión
│   └── render/               Escenas y renders (Python + three.js)
├── imagenes/           Renders: conjunto, caja abierta, cortes, tapa, perilla, motor, despiece
└── calculos/           RESUMEN.txt y salida_del_script.txt

2_PLANOS/
├── Planos_Caja_PWM.pdf    6 hojas A3: caja · tapa · perilla y montaje · base y soporte del motor ·
│                          conjunto y lista de piezas · plantilla de perforación de la placa (1:1)
├── hoja1 … hoja6 (.png)
└── fuente/                planos.py + lib_plano.py

3_PLACA_PCB/
├── M4_LED_v4_hoja_unica.pdf          Cobre + serigrafía en una hoja (tóner), con marcas de corte
├── M4_LED_v4_mascara_cobre.pdf       Máscara de cobre
├── M4_LED_v4_serigrafia_toner.pdf    Serigrafía del lado de componentes
├── M4_LED_v4_montaje.png             Ubicación de los componentes
├── LEEME_PLACA.txt                   Lista de componentes, umbrales para 9 V y alturas que usa la caja
└── fotos/                            Placa terminada

4_ESQUEMATICO_Y_PCB/
├── PWM_Motor_LED.zip      Entrega para Moodle: proyecto para CircuitMaker + PDF + Gerber + lista de materiales
├── PWM_Motor_LED/         El mismo contenido sin comprimir
│   ├── KiCad/             Esquemático y placa (formato KiCad 6, se importa en CircuitMaker con File » Import)
│   ├── PDF/               Esquemático, cobre 1:1, serigrafía 1:1 y ensamble
│   ├── Gerber/            Gerber + taladrado
│   ├── Imagenes/          Esquemático y vistas de la placa (PNG)
│   ├── Lista_de_materiales.csv
│   └── LEEME.txt          Cómo importarlo en CircuitMaker
└── fuente/                Scripts que arman el esquemático y la placa (generar.sh)

5_ENTREGA/
├── INDICADORES_DE_EVALUACION.md   Rúbrica del manual (50 pts): documentación, placa y presentación
├── PENDIENTES.md                  Qué está listo y qué falta para el 17/12/2026 18:30
└── Manual_Proyecto_Nanotecnologia_UCSA_2026.pdf
```

## Esquemático y placa (CircuitMaker)

El manual pide el esquemático y la placa hechos en CircuitMaker 2. CircuitMaker importa proyectos de KiCad. Por eso, en [`4_ESQUEMATICO_Y_PCB`](4_ESQUEMATICO_Y_PCB) están en formato KiCad 6.

- **Esquemático**: símbolos de las bibliotecas oficiales, en 4 bloques (alimentación, oscilador NE555, etapa de potencia e indicador). Tiene 48 componentes y 29 redes.
- **Placa**: 100 × 100 mm, una capa. Las posiciones, las pistas y la serigrafía son las de la placa armada (v4), tomadas de las máscaras de tóner.
- **Comprobaciones**: el DRC da 0 errores y 0 conexiones sin hacer. El esquemático y la placa tienen exactamente las mismas conexiones.

Para importarlo: en CircuitMaker, *File » Import* y elegir `KiCad/PWM_Motor_LED.kicad_pro`. Los detalles están en [`LEEME.txt`](4_ESQUEMATICO_Y_PCB/PWM_Motor_LED/LEEME.txt).

![Esquemático](4_ESQUEMATICO_Y_PCB/PWM_Motor_LED/Imagenes/esquematico.png)

## Regenerar

```bash
pip install manifold3d trimesh numpy rtree matplotlib
python3 1_DISENO_3D/modelo/caja_m4.py          # STL -> variantes/ e impresion/ (+ verificación)
python3 1_DISENO_3D/modelo/caja_m4.py 30       # lo mismo para un motor de Ø30
python3 2_PLANOS/fuente/planos.py               # PDF y PNG -> 2_PLANOS/
python3 1_DISENO_3D/modelo/instrucciones_pdf.py # PDF de impresión
```

Los parámetros que más se tocan (agujeros de la placa, potenciómetro, alto de los LED, motor) están en [`COMO_REGENERAR.txt`](1_DISENO_3D/modelo/COMO_REGENERAR.txt).

## Antes de imprimir: medir la placa

La caja usa estas medidas de la placa armada. Si alguna es distinta, cambiar el parámetro y regenerar:

| Medida | Valor | Parámetro |
|---|---|---|
| Agujeros de fijación (centro) | 11,5 / 88,5 mm desde la izquierda · 6,5 / 93,5 mm desde el frente | `AGUJEROS` |
| Eje del potenciómetro | 46,7 mm desde la izquierda · 9 mm sobre la placa | `POT_X`, `POT_AX_H` |
| Punta del eje | 3 mm adentro del borde frontal | `POT_TIP` |
| Componente más alto | 25 mm | `H_COMP` |
| Punta de los LED | 9 mm sobre la placa | `H_LED` |
| Diámetro del motor | 37 mm | `D_MOTOR` |

La [hoja 6 de los planos](2_PLANOS/hoja6_placa.png) es una plantilla 1:1 para marcar los 4 agujeros. Las cruces coinciden con las marcas de las esquinas del cobre.

## Lista de materiales (no impresos)

| Cant. | Pieza |
|---|---|
| 4 | Tornillos M3 × 40 (tapa → columnas → placa → caja) |
| 4 | Tornillos M3 × 8 (base → caja, desde abajo) |
| 2 | Tornillos M3 × 30 + 2 tuercas M3 (abrazadera del motor; M3 × 35 para Ø42) |
| 4 | Patas de goma autoadhesivas Ø10 |
| 1 | Broca de 3,2 mm (o 3 mm) para los agujeros de la placa |
| — | Cable para la alimentación de 12 V y para el motor |

## Armado

1. **Placa**: perforar los 4 agujeros de Ø3,2 en las marcas de las esquinas del cobre ([plantilla](2_PLANOS/hoja6_placa.png)).
2. **Caja a la base**: 4 × M3 × 8 desde abajo. Las cabezas quedan en los rebajes. La caja encaja en el marco guía.
3. **Placa en la caja**: apoyarla en las 4 columnas, con el potenciómetro hacia el frente.
   - Cable de 12 V por la ventana izquierda hasta J1.
   - Cable del motor por la ventana derecha hasta J2.
   - Ajustar los tornillos de las borneras.
4. **Tapa**: el reborde entra en la caja y las guías de luz bajan sobre los LED. Poner 4 × M3 × 40 desde arriba. Pasan por la placa y se roscan en las columnas del piso. Ajustar sin forzar.
5. **Perilla** ([detalle](2_PLANOS/hoja3_perilla.png)):
   1. Girar el potenciómetro todo a la izquierda.
   2. Meter la perilla por el agujero del frente, con la marca en **MIN**.
   3. Empujarla sobre el eje hasta que quede a 1 mm del frente.
   4. Si queda floja: una gota de cianoacrilato en el eje.
6. **Motor**:
   1. Apoyarlo en la cuna con el eje hacia el frente.
   2. Poner el fleje y los 2 × M3 × 30 desde arriba, con las tuercas en los alojamientos de abajo de la base.
   3. Poner el disco a presión en el eje.
7. **Patas de goma** en los 4 rebajes de abajo de la base.

Si al girar la perilla a la derecha la velocidad baja, el potenciómetro está cableado al revés: intercambiar los cables de sus dos patas de los extremos.

![Caja abierta](1_DISENO_3D/imagenes/02_caja_abierta.png)
