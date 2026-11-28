# Verificación · iteración 5

Fuentes cotejadas: `results/validacion.json`, `results/ranking.csv`, `results/top.md`, `loop/FINDINGS.md` (F11–F18), `loop/robustez_iter3.md`, `viewer/data.json`, NOTES de `okr_khipu_main.csv` (Open Quipu, large) y búsquedas web. sciencenews.org, cambridge.org y archaeology.org no se pudieron abrir: lo de Urton y Chu sale de resúmenes del buscador.

Recuento (38 afirmaciones): VERIFICADO 20 · FALSO 4 · SOBREAFIRMA 5 · DESACTUALIZADO 3 · INCONSISTENTE 4 · NO VERIFICABLE 2.

## README.md

| # | Afirmación | Fuente | Estado | Corrección |
|---|---|---|---|---|
| 1 | 103 evaluables de 584; p en 90; 13 con p < 0,05; 3 con q < 0,1 (KH0408, KH0494, KH0131) | validacion.json, ranking.csv (q 0,0599 los tres) | VERIFICADO | Opcional: «(500 mezclas; con 2.000, KH0008 también tiene q 0,034, F18)». |
| 2 | Con 0,60: 40 frente a 25,8; p 0,002 | top.md, validacion.json (25,764) | VERIFICADO | — |
| 3 | 20 modelos falsos dan exceso parecido | validacion.json (4,56–9,16; Huánuco 12.º de 21) | VERIFICADO | — |
| 4 | Ranking por robustez: KH0494, KH0008, KH0480, KH0131, KH0408; 6.º KH0321; seis ataques; 179 permutaciones | robustez_iter3.md, F14 | VERIFICADO | — |
| 5 | «Solo 4 de los 13 son específicos (p_esp < 0,05): KH0507, KH0008, KH0494, KH0480» | robustez_iter3.md: KH0480 p_esp 0,050 y su ataque (f) no pasa («-bcde-»); KH0131 también 0,050 | FALSO | «Solo 3 de los 13 son específicos de Huánuco frente a las permutaciones (p_esp < 0,05): KH0507, KH0008 y KH0494; KH0480 y KH0131 quedan en el límite (p_esp 0,050).» |
| 6 | Finalistas KH0494 (q 0,034, p_esp 0,033) y KH0008 (q 0,034, p_esp 0,017; lo distingue el color); KH0480 y KH0131 en el límite | F18 | VERIFICADO (F18 no tiene línea «Estado»; conviene añadir «CONFIRMADO» o «PROPUESTO») | — |
| 7 | Los motivos propios nunca aparecen juntos | F15 (0 registros; 0,04 en mezclas) | VERIFICADO | Opcional: añadir «(también ~0 en las mezclas: no es evidencia a favor ni en contra)». |
| 8 | «Ninguna conclusión depende de nudos dudosos» | F16: solo se revisaron las ventanas del top 6 por robustez | SOBREAFIRMA | «Ninguna cuerda de las ventanas del top 6 por robustez depende de nudos dudosos (F16).» |
| 9 | Leer VA 42607 completo no cambia KH0480 | F16 | VERIFICADO | — |
| 10 | Control positivo: Fisher p 0,60; permutación p 0,75 | F11 | VERIFICADO | — |
| 11 | 277 registros con < 6 grupos; 0 en 36.394 de 36.396 | F12, validacion.json | VERIFICADO | — |
| 12 | Sobre el modelo (Mori y Malpartida, Helmer; 60, 120, 40; 4.000 sin fuente) | F13 | VERIFICADO | — |
| 13 | Uso del corpus: 584 KH, 580 QU, 1.028 no colgantes, 103 con grupo 0 | F2, F7, F13 | VERIFICADO | — |
| 14 | Límites | F11, F18 (H31 «anotado como límite») | DESACTUALIZADO | Añadir: «- El corpus no trae KH0608–KH0630 de Incahuasi; la prueba de sitio (H31) no tiene potencia: 3/11 frente a 7/92, Fisher p 0,072 (F18).» y «- El color pesa: KH0008 se distingue de sus mezclas por el color, no por la estructura (F18).» |
| 15 | «Pregunta principal: nivel 2 (los cinco quipus…)» + «Salidas: `results/top.md` (top 5…)» | top.md = top 5 por puntaje | INCONSISTENTE | En Salidas: «`results/top.md` (top 5 por puntaje entre los validados; la respuesta de nivel 2 es el ranking por robustez de `loop/robustez_iter3.md`, con finalistas KH0494 y KH0008, F18)». |
| 16 | Validación 2: «Ranking: … ordenados por puntaje» | run.py | INCONSISTENTE | Añadir: «Es el orden de `results/top.md`; el ranking final pasa además los seis ataques de robustez (Resultados).» |

## loop/etnohistoria_iter4.md

| # | Afirmación | Fuente | Estado | Corrección |
|---|---|---|---|---|
| 17 | Frase 1 (KH0494, «estructura compatible… sin que signifique que registre lo mismo») | F14, F18 | VERIFICADO | — |
| 18 | Frase 2: «leemos la coincidencia como señal de un formato contable inca común» | F11: la firma no distingue los quipus administrativos (p 0,60 / 0,75) y premia la costa sur | SOBREAFIRMA | «Según Urton y Chu, los quipus de Incahuasi llevan la cuenta de productos guardados, como maní, ají y frijol, y no de turnos de trabajo; por eso no leemos la coincidencia como un registro de mit'a. Es una coincidencia de estructura numérica, y nuestro control positivo muestra que la firma no distingue por sí sola los quipus administrativos conocidos.» |
| 19 | Frase 3: «KH0008 muestra la misma compatibilidad estructural» | F18: lo distingue de sus mezclas el color, no la estructura | SOBREAFIRMA | «KH0008 también supera a sus mezclas y a casi todos los modelos falsos, pero lo que lo separa de sus mezclas es el color de los grupos, no las sumas; además no tiene procedencia ni fecha conocidas, así que no podemos ubicarlo en un lugar ni en una época.» |
| 20 | Frase 4 (probar los hermanos del lote) | F17 | VERIFICADO | — |
| 21 | Urton y Chu 2015, «Accounting in the King's Storehouse», *LAA* 26(4): 512–529; *checks and balances*; unidades estándar | resumen Cambridge, Harvard | VERIFICADO | — |
| 22 | Urton y Chu 2019, «The Invention of Taxation in the Inka Empire», *LAA* 30(1); impuesto; alternativa de semilla (Hyland) | Cambridge, Science News (extractos) | VERIFICADO | — |
| 23 | Enterrados bajo maní, ají y frijol negro | resumen 2019 | VERIFICADO | — |
| 24 | Esquema «número grande, 208, resultado del número grande menos 208» | Science News: 13.328, luego 208 y **cuatro** valores que con 208 suman 13.328; NOTES UR268: «Big # (in thousands), 208, around 1,000 + 1…» | SOBREAFIRMA (leve) | «número grande (miles), el valor fijo 208 y otros valores que, sumados con 208, dan el número grande (Science News: 13.328)». |
| 25 | En el ají, un fijo de ~11 % del depósito medio | Science News da 11 % en un extracto y ~2 % en otro | NO VERIFICABLE | Quitar el porcentaje o decir «un valor fijo (10 o 15)». |
| 26 | «Lo llaman “primera evidencia”» (atribuido a los autores) | Es el titular de Science News: «may hide the first evidence» | SOBREAFIRMA | «Science News lo presenta como posible primera evidencia de un impuesto inca.» |
| 27 | El formato no aparece en quipus de otras partes del Tawantinsuyu | resumen 2019 («not encountered on khipus from elsewhere») | VERIFICADO | — |
| 28 | «UR256 es un “match” de UR267B»; los pares «repiten casi los mismos datos» | NOTES: UR267A «UR255 'Match'»; UR267B «UR256 partial 'match'» | FALSO | «El corpus anota UR255 como “match” de UR267A y UR256 como “match parcial” de UR267B.» |
| 29 | UR255 ↔ UR267A («Khipu del Ají», Sector A, UA 7, 24-F) | NOTES | VERIFICADO | — |
| 30 | 23 quipus más de 2016 (JC001–JC023, Sector B) | sin fuente abierta | NO VERIFICABLE | Marcar «(sin verificar)». |
| 31 | F17: Incahuasi cuenta bienes, no turnos | Urton y Chu 2015, 2019 | VERIFICADO | — |

## viewer/index.html

| # | Texto | Fuente | Estado | Corrección |
|---|---|---|---|---|
| 32 | Encabezado «· 600 fichas» | corpus Medium | VERIFICADO | — |
| 33 | renderValidation, Lectura: «El ranking por robustez del loop pone primero a KH0494 (Incahuasi), KH0008 y KH0480… Los cinco candidatos…» | F18 | DESACTUALIZADO | «El ranking por robustez pone primero a KH0494 (Incahuasi) y KH0008: son los únicos que superan a sus mezclas (q 0,034 con 2.000 mezclas) y son propios de Huánuco frente a las 179 permutaciones de sumas; KH0480 y KH0131 quedan en el límite. … Los candidatos son estructuras compatibles con el modelo, no traducciones ni registros del mismo contenido.» |
| 34 | renderDetail: con `m.p == null` muestra «—» y «las mezclas lo alcanzan» (13 registros: KH0243, KH0275, KH0466…) | data.json | FALSO | `${m.p == null ? (rec.k === "QU1001" ? "modelo" : "mezclas insuficientes: no se prueba") : m.p < 0.05 ? "supera a sus mezclas" : "las mezclas lo alcanzan"}` |
| 35 | pillFor y filtro «Validados»: `r.m.p < 0.05` con p null da true en JS, así que los 13 sin p salen en «Validados» | data.json | FALSO | Usar `r.m.p != null && r.m.p < 0.05` en `pillFor` y en `renderList`. |
| 36 | Lista «#rank» y título «puesto N» = puesto por puntaje (KH0494 sale «puesto 10») | ranking.csv | INCONSISTENTE | Añadir marca «finalista» a KH0494 y KH0008, o «puesto N por puntaje». |

## Otros

| # | Lugar | Estado | Corrección |
|---|---|---|---|
| 37 | `results/top.md`: título «Candidatos al género…» con KH0358 (RECHAZADO, F14) y KH0536 (DÉBIL, diminuto) sin nota de robustez | INCONSISTENTE | Primera línea: «Top 5 por puntaje entre los validados (500 mezclas). El ranking final por robustez está en `loop/robustez_iter3.md`; finalistas KH0494 y KH0008 (F18).» (en `run.py`, que lo genera). |
| 38 | `loop/STATE.md` l. 7: «sin exceso global (p 0,307)» y top 5 por puntaje | DESACTUALIZADO | «con umbrales fijos hay exceso (0,60: 40 frente a 25,8), pero los modelos falsos dan uno parecido (F13); ranking por robustez KH0494, KH0008, KH0480, KH0131, KH0408; finalistas KH0494 y KH0008 (F18)». |
