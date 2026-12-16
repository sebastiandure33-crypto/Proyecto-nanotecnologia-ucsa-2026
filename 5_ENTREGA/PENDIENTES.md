# Lo que falta para la entrega (17/12/2026, 18:30 h)

Estado al 16/12/2026. Los indicadores con sus puntos están en [INDICADORES_DE_EVALUACION.md](INDICADORES_DE_EVALUACION.md).

✅ listo · ⚠️ falta un paso · ❌ falta hacerlo

## Resumen

| Entregable | Estado | Pts en juego |
|---|---|---|
| Diapositivas (máx. 10) | ❌ falta | 5 |
| Ensayo de la exposición (15 min) | ❌ falta | 5 |
| Documento PDF impreso (máx. 15 págs.) | ❌ falta | 20 |
| Esquemático y PCB en CircuitMaker → .zip a Moodle | ⚠️ zip listo, falta importar en CircuitMaker y subir | 10 |
| Placa física funcionando y llevada a la exposición | ⚠️ funciona a 9 V, falta probar a 12 V con el motor | 10 |
| Caja impresa en 3D (extra, no suma puntos) | ⚠️ STL listos, falta imprimir | — |

## Presentación (15 pts)

- ❌ **Slides (5 pts):** no están hechos. Máximo 10. Se suben a Moodle antes de las 18:30.
  Material que ya está en el repo:
  - Esquemático: [`4_ESQUEMATICO_Y_PCB/PWM_Motor_LED/Imagenes/esquematico.png`](../4_ESQUEMATICO_Y_PCB/PWM_Motor_LED/Imagenes/esquematico.png).
  - Vistas de la placa (cobre y componentes): [`4_ESQUEMATICO_Y_PCB/PWM_Motor_LED/Imagenes/`](../4_ESQUEMATICO_Y_PCB/PWM_Motor_LED/Imagenes/).
  - Fotos de la placa armada: [`3_PLACA_PCB/fotos/`](../3_PLACA_PCB/fotos/).
  - Renders de la caja: [`1_DISENO_3D/imagenes/`](../1_DISENO_3D/imagenes/).
- ❌ **Exposición (5 pts):** falta repartir quién habla de qué y ensayar con reloj (15 min como máximo). Revisar el turno en la planilla de organización.
- ✅ **Placa impresa (5 pts):** está hecha. Llevarla a la exposición con:
  - fuente de 12 V;
  - motor;
  - si se puede, un video corto funcionando, por si algo falla en el momento.

## Diseño e impresión de la placa (15 pts)

- ⚠️ **Diseño esquemático (5 pts):** está hecho en formato KiCad 6. Falta:
  1. En CircuitMaker 2: *File » Import* → `4_ESQUEMATICO_Y_PCB/PWM_Motor_LED/KiCad/PWM_Motor_LED.kicad_pro`.
  2. Revisar que se vean el esquemático y la placa. Si el plano de masa aparece vacío: *Tools » Polygon Pours » Repour All*.
  3. Guardar el proyecto y subir el .zip a Moodle. El zip ya está armado: [`4_ESQUEMATICO_Y_PCB/PWM_Motor_LED.zip`](../4_ESQUEMATICO_Y_PCB/PWM_Motor_LED.zip). Si se exporta desde CircuitMaker, agregarlo también.
  4. Si la importación falla: anotar el mensaje de error y volver a pedir el ajuste.
- ✅ **Identificación de componentes (2 pts):** cada componente tiene referencia y valor, en el esquemático y en la serigrafía.
- ✅ **Seguridad en las conexiones (3 pts):**
  - El DRC da 0 errores y 0 conexiones sin hacer.
  - Protecciones en el circuito: fusible F1, diodo D1 contra la polaridad invertida y diodo D4 de rueda libre del motor.
- ✅ **Impresión final de la placa (3 pts):** placa de cobre atacada con ácido, perforada y con serigrafía.
- ⚠️ **Circuito energizado (2 pts):** funciona con 9 V. Falta confirmar con 12 V y con el motor conectado. Con 9 V el LED rojo casi no prende, porque los umbrales están pensados para 12 V.

## Documentación (20 pts), impresa

❌ El documento no está hecho. Faltan estos datos del grupo para la carátula y el Gantt:

- [ ] Integrantes (3 o 4) y qué hizo cada uno
- [ ] Profesor, carrera y curso o semestre
- [ ] Título del proyecto
- [ ] Fechas de cada etapa (diseño, compra, placa, armado, pruebas, caja)
- [ ] Gastos (para la sección Recursos)

| Sección | Pts | Material que ya existe |
|---|---|---|
| Carátula | 1 | — (faltan los datos del grupo) |
| Índice enlazado | 1 | — |
| Resumen | 2 | — |
| Introducción | 1 | — |
| Objetivos general y específicos | 4 | — |
| Alcance | 1 | — |
| Cronología y Gantt | 1 | — (faltan las fechas) |
| Recursos | 1 | [Lista de materiales](../4_ESQUEMATICO_Y_PCB/PWM_Motor_LED/Lista_de_materiales.csv), [LEEME_PLACA.txt](../3_PLACA_PCB/LEEME_PLACA.txt) |
| Esquemático | 2 | [01_Esquematico.pdf](../4_ESQUEMATICO_Y_PCB/PWM_Motor_LED/PDF/01_Esquematico.pdf) |
| Diseño PCB | 2 | [PDF de la placa](../4_ESQUEMATICO_Y_PCB/PWM_Motor_LED/PDF/), [imágenes](../4_ESQUEMATICO_Y_PCB/PWM_Motor_LED/Imagenes/) |
| Resultados | 2 | Fotos de la placa; prueba a 9 V |
| Conclusión | 1 | — |
| Bibliografía | 1 | — |

Formato: Arial o Times New Roman, texto de 11 pt y títulos de 14 pt, 15 páginas como máximo, en PDF. Se entrega **impreso**: dejar tiempo para imprimir.

## Orden sugerido para mañana

1. Importar en CircuitMaker y subir el zip a Moodle.
2. Probar con 12 V y el motor; sacar fotos o grabar un video.
3. Hacer el documento e imprimirlo.
4. Hacer las diapositivas y subirlas a Moodle.
5. Ensayar la exposición.
