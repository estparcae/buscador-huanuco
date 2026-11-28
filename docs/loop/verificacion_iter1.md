# Verificación, iteración 1

Fecha: 28-nov-2026. Fuentes de control: página oficial de bases (`scratchpad/mht/page.txt`, hackatonquipu.com, sección «El modelo» y §1–20), README de Open Quipu (`scratchpad/oq/quipus/README.md`) y consultas directas a `medium/quipus.sqlite`, notas del pptx (`research_notes/.../hackathon_bases_y_materiales.md` §4), búsquedas web. arxiv.org, huggingface.co y zenodo.org no resuelven desde la sesión: lo de esas fuentes se verificó solo por resúmenes de buscador.

Estados: VERIFICADO · FALSO · SIN FUENTE · NO VERIFICABLE.

Abreviaturas: **EA** = `reports/Hackathon Quipu estado del arte.md`; **RM** = `hackathon-quipu/README.md`; **TOP** = `hackathon-quipu/results/top.md`; **HU** = `hackathon-quipu/quipu/huanuco.py`.

## A. Modelo QU1001: huanuco.py contra la ficha oficial y el pptx

| # | Afirmación | Dónde | Estado | Corrección / nota |
|---|---|---|---|---|
| A1 | Los 26 colgantes de HU (orden, valor, color Ascher, grupo) | HU `PENDANTS` | VERIFICADO | Coinciden uno a uno con la tabla `cord` de la página oficial (huanuco:cord:1…26). |
| A2 | Subsidiarias 3.1 = 10 BL y 4.1 = 20 BL | HU `SUBSIDIARIES` | VERIFICADO | Igual a la ficha. |
| A3 | Espaciado 2, 4, 2, 3, 6, 2, NULL cm por grupo, grupos 1-2, 3-6, 7-12, 13-21, 22-24, 25, 26 | HU `SPACING_CM` | VERIFICADO | Igual a `model_group_spacing` (marcado «illustrative»). |
| A4 | «26 colgantes y 2 subsidiarias, en 7 grupos» | RM «El modelo» | VERIFICADO | La página dice «28 cuerdas». |
| A5 | Estatal (800 + 700) + 500 = 2.000; local (800 + 580) + 500 = 1.880; grupo 5 (68, 40, 40) fuera | RM, HU | VERIFICADO | Texto literal de la página: «La ficha no es simétrica: el tramo local suma 580, no 700». |
| A6 | Cuerda 8 (plata) = 60 | HU | VERIFICADO (con aviso) | La ficha oficial pone 60. El testimonio del pptx dice «60 y 60» (120). HU sigue a la ficha, que es la referencia del reto. Conviene decirlo en el pitch como supuesto declarado. |
| A7 | Cuerda 7 (oro, «3 de cada 100») = 120 | HU | VERIFICADO | 3 % de 4.000 = 120; la ficha pone 120. |
| A8 | Sal («60, 40 o 50») | HU cuerda 16 = 40 | VERIFICADO | La ficha elige 40; coca = 60 (cuerda 17). Productores = 40+40+40+60 = 180, igual a la tabla del pptx. |
| A9 | Grupo 4 = 580 (ganado 240 + productores 180 + cazadores/artesanos 160) | HU | VERIFICADO | 240+40+40+40+60+40+40+40+40 = 580. |
| A10 | Bloque «Local (otros)»: tambo 68, cargadores 80, vírgenes 40 = 188 | EA §modelo; notas §4 (diap. 5) | FALSO respecto de la ficha | La ficha oficial tiene 68, 40, 40 = 148 (cuerdas 22–24, BL, GG, GG). Los 80 de cargadores no aparecen como una cuerda. Decir «148 en la ficha (188 en la tabla del pptx)». |
| A11 | Transcripción de 23 cuerdas; modelo dibujado con «unas 29 colgantes» (notas: «unas 27 a 29») | EA §modelo; notas §4 | FALSO | La ficha tiene 26 colgantes + 2 subsidiarias = 28 cuerdas. Las 23 «cuerdas» son del testimonio, no del quipu modelo. |
| A12 | Categorías 1–6 suman 1.380, no 1.500 | EA §modelo | VERIFICADO | 800 + 580 = 1.380; la página oficial lo reconoce (local 1.880). Desactualizado decir que hay que «resolverlo con el autor»: la ficha fija 2.000 / 1.880. |
| A13 | Colores de diap. 6 («120, 60, 120, 60 (blancas)», 500 «crema») | notas §4 | FALSO respecto de la ficha | La ficha da AB (marrón claro) a 7–10 y W a 25. Usar los códigos de la ficha, no la lectura del pptx. |
| A14 | El deck tiene 9 diapositivas | EA §modelo; notas §4 | NO VERIFICABLE | La página oficial describe el PDF como «Ocho diapositivas». El pptx local puede tener una más (diap. 9, «Actividad 2»). Citar el PDF oficial. |
| A15 | Etiquetas de grupo «Yanaconas y mitmas (150+150+200+200)» = 700 | HU `GROUPS` | VERIFICADO | Tabla del pptx: yanaconas 300 + mitmas 400 = 700. |

## B. Bases del evento (EA contra la página oficial)

| # | Afirmación | Dónde | Estado | Corrección |
|---|---|---|---|---|
| B1 | Fechas, sede, modalidad, zona horaria | EA intro | VERIFICADO | |
| B2 | Tope 35 equipos: 15 presenciales y 20 remotos | EA §1 | VERIFICADO | 60 + 80 personas. |
| B3 | La inscripción «cerró el 26 de noviembre» | EA §1 | FALSO | Página oficial §5: plazo «25 Noviembre». |
| B4 | Rúbrica 25/25/35/15; desempates; premios S/ 2.500, 1.500, 800 | EA §1 | VERIFICADO | |
| B5 | Pitch 5 + 3 (§11, §13) contra 3 + 2 (§18) | EA §contradicciones | VERIFICADO | |
| B6 | Deliberación 13:00–13:30 (§13) contra 11:00–11:30 «con clausura a las 11:30» (§18) | EA §contradicciones | FALSO (parcial) | §18: deliberación 11:00–11:30, **premiación 11:30–12:30, clausura 12:30–13:00**. |
| B7 | Declaración de nivel 20:30–21:15 (§6) contra «19:30–20:00» (§18) | EA §contradicciones | FALSO (parcial) | §18: formación de equipos y declaración **20:00–20:30**; 19:30–20:00 es la presentación de las preguntas. La contradicción con §6 existe. |
| B8 | «Todos los equipos se presentarán» y «Solo 10 equipos pitchearan» | EA §contradicciones | VERIFICADO | Ambas en §13. |
| B9 | Checkpoint 3 sábado 18:00–20:00; cierre 09:15 domingo; pitches 10:00 | EA | VERIFICADO | |
| B10 | No se pudo leer hackatonquipu.com | EA §no verificado | FALSO (desactualizado) | La página ya se leyó (bases, modelo, recursos). |
| B11 | «El esquema del corpus oficial es desconocido» / «si deriva del OKR es una inferencia» | EA intro y §no verificado | FALSO (desactualizado) | La página oficial lo define: Open Quipu (Small, Medium, Large), MIT, basado en OKR 2.1.0; Medium = 600 fichas y 52.706 cuerdas; incluye color Ascher y espaciado; Large incluye tablas OKR (nudos, color, fibra). |

## C. Corpus (RM y TOP contra Open Quipu)

| # | Afirmación | Dónde | Estado | Corrección |
|---|---|---|---|---|
| C1 | Edición Medium, 600 fichas | RM | VERIFICADO | `select count(*) from quipu` = 600; cord = 52.706; nivel 1 = 37.526. |
| C2 | «587 registros con cuerdas de las 600 fichas» | RM, TOP | VERIFICADO (precisar) | 587 = registros KH con cuerdas de nivel 1; son 583 fichas QU (605 referencias KH en total). Conviene escribir «587 registros KH (583 fichas QU)». |
| C3 | Basada en OKR 2.1.0, MIT | RM | VERIFICADO | README de Open Quipu. |
| C4 | Tabla de colores `large/csv/okr_ascher_color_dc.csv` | RM | VERIFICADO | Existe. |
| C5 | 102 evaluados; 265 + 220 no evaluados | TOP | VERIFICADO | Suma 587; igual a `validacion.json`. |
| C6 | Museo, procedencia y nº de cuerdas de nivel 1 de KH0008 (146), KH0359 (173), KH0007 (42) | TOP | VERIFICADO | Consulta a Medium. |
| C7 | KH0358/KH0359 «Paracas», Gotemburgo | TOP | VERIFICADO | Nº de museo 31.37.2.a/b; no son los dos quipus wari de Milillo (1932.08.0001/0002). |
| C8 | Afirmación implícita de evidencia de nivel 3 | RM «Validación» | VERIFICADO con aviso | El propio control negativo pone a Huánuco 14.º de 21: el exceso no es específico del modelo. El pitch debe decirlo así, no como prueba de género. |

## D. Literatura (EA)

| # | Afirmación | Dónde | Estado | Corrección / fuente |
|---|---|---|---|---|
| D1 | Hyland et al. 2025, *Science Advances*: KH0631, cuerda principal de cabello humano ~1498, dieta de plebeyo | EA §frentes | VERIFICADO | Sci. Adv. 11(33) eadv1950, 13-ago-2025; portal St Andrews, NPR. |
| D2 | Brezine et al. 2024, *LAA*: 630 quipus inca, nomenclatura KH#### | EA | VERIFICADO | doi:10.1017/laq.2023.71 (online 12-feb-2024). Autores: Brezine, Clindaniel, Ghezzi, Hyland, Medrano. |
| D3 | Medrano & Khosla 2024, *LAA*: nudos numéricos «lo único que se interpreta de forma consistente», código MIT | EA | VERIFICADO | doi:10.1017/laq.2024.5; analizan 650 quipus. |
| D4 | OKR = 619 quipus, 54.403 cuerdas, 110.677 nudos | EA | VERIFICADO (fuente secundaria) | Es la cifra del preprint arXiv 2607.00185, no un dato oficial del OKR. Atribuirla así. |
| D5 | OKR v2.1.0 en Zenodo (18025748), administrado por el Open Khipu Research Laboratory bajo FitzPatrick | EA | VERIFICADO | Registro Zenodo 18025748; ficha de Harvard. |
| D6 | FitzPatrick 2026: teoría de nudos, formas transformables sin desatar | EA | VERIFICADO | «Knot Tricks…», *Latin American Antiquity*, online 30-mar-2026. Agregar la revista. |
| D7 | Santa: refinado por FitzPatrick 2024; volumen y DOI «no verificados» | EA | VERIFICADO | *Ethnohistory* 71(4):443–469, doi:10.1215/00141801-11266328. La propuesta original es Medrano y Urton 2018. |
| D8 | Preprint 2607.00185: torsión discrimina quipus imperiales; verifica Santa | EA | VERIFICADO (resumen) | Autoría: un solo autor según buscador (no confirmado en texto completo). Sin revisión por pares. |
| D9 | Reanálisis de 650 quipus (arXiv 2610.38580): tamaño confunde, clustering no supera nulos | EA | VERIFICADO (resumen) | Maria Contreras, 28-oct-2026; tamaño explica 42–70 % de la varianza. Es una revisión del mismo autor que 2607.00185, con datos KFG. |
| D10 | Thompson 2024, *Ñawpa Pacha*: conexión numérica entre dos quipus de Arica, uno el más grande registrado | EA | VERIFICADO | *Ñawpa Pacha* 45(1):83–104; el grande tiene >1.800 cuerdas (prensa). |
| D11 | Milillo et al. 2023, *Heritage*: 2 quipus wari de Gotemburgo, indigoides, cochinilla, flavonoide; «no standard protocol…» | EA | VERIFICADO | *Heritage* 6(3):2355–2378, doi:10.3390/heritage6030124. |
| D12 | Hyland, Bennison & Hyland 2021, LARR: tablas de quipu, quipu de Rapaz como «constitución», filología | EA | SIN FUENTE (parcial) | El artículo (LARR 56(2):400–416, doi:10.25222/larr.1032) trata las tablas de quipu de San Pedro de Casta. Rapaz no está en él: citar a Salomon (o Peters & Salomon) para Rapaz. |
| D13 | Collata, 95 signos | EA | VERIFICADO | Hyland 2017, *Current Anthropology* 58(3). Provisional, como dice EA. |
| D14 | ~2.830 cadenas de color, blanco en 77,7 %; ~20 % del KFG sin torsión | EA | NO VERIFICABLE | Fuentes de terceros (khipu-computational-toolkit, KFG) no leídas. Recalcular desde Open Quipu si se usan en el pitch. |
| D15 | Total mundial «~1.000 quipus» | EA | SIN FUENTE | El propio EA lo admite. No usarlo; el registro KH de Open Quipu tiene 702 entradas. |
| D16 | Álvarez 2025 (Ministerio de Cultura, fechados bayesianos); Nerantzis 2025; PubMed 32770752; PMC7065742; Smithsonian MCI | EA | NO VERIFICABLE | No revisados en esta iteración (dominios bloqueados o fuera de prioridad). |

## Conteo

- VERIFICADO: 37 (varios con aviso o precisión: A6, A12, C2, C8, D4, D8, D9)
- FALSO: 8 (A10, A11, A13, B3, B6, B7, B10, B11)
- SIN FUENTE: 2 (D12, D15)
- NO VERIFICABLE: 3 (A14, D14, D16)
