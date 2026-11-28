# Verificación · iter 7

Corpus: `oq/quipus/medium/quipus.sqlite` (600 fichas en la tabla `quipu`). Re-corridas propias (scratchpad `v7/`): p_esp, al revés (500), grupos enteros y corridas (2.000, semilla 1549) para los 8 candidatos con las funciones de `explore/matriz_robustez.py`; color grueso con 500 mezclas y otra semilla (7) para 5 candidatos; p_esp de las variantes sin color de `explore/esceptico_iter6.py` para los 8. No re-corridos (costo): q BH y pesos (se comprobó solo que coinciden con F23 y con los valores esperados de F14).

`results/validacion.json` cambió durante la iteración (11:11, `run.py` corrido de nuevo): top5 reales **9** frente a 3,8 mezcladas, **p 0,004** (antes 5 y p 0,307). Todo lo demás igual (103 evaluables, 90 con p, 13 con p < 0,05, 3 con q < 0,1; 0,60: 40 frente a 25,8, p 0,002; Huánuco 12.º de 21).

Estados: VERIFICADO · FALSO · DESACTUALIZADO · INCONSISTENTE · INCOMPLETO · NO VERIFICADO.

| # | Archivo | Afirmación | Comprobación | Estado | Corrección |
|---|---|---|---|---|---|
| 1 | results/matriz_robustez.md | p_esp de los 8 (0,033 · 0,017 · 0,050 · 0,050 · 0,289 · 0,689 · 0,700 · 0,011) | re-corrido: idéntico | VERIFICADO | — |
| 2 | results/matriz_robustez.md | Al revés de los 8 (0,0060 … 0,096) | re-corrido (500, semilla 1549): idéntico | VERIFICADO | — |
| 3 | results/matriz_robustez.md | Grupos enteros de los 8 (0,045 … 0,0017) | re-corrido (2.000): idéntico, incl. evaluables (KH0480 1.043) | VERIFICADO | — |
| 4 | results/matriz_robustez.md | Corridas de los 8 (0,0035 … 0,070) | re-corrido (2.000): idéntico | VERIFICADO | — |
| 5 | results/matriz_robustez.md | Color grueso KH0494 0,278 · KH0008 0,453 · KH0408 0,0005 · KH0507 0,048 · KH0321 0,097 | 500 mezclas, semilla 7: 0,255 · 0,435 · 0,002 · 0,039 · 0,076 (mismo lado de 0,05) | VERIFICADO (tolerancia de semilla) | — |
| 6 | results/matriz_robustez.md | «pasa X/8» (6,6,6,6,6,4,5,4) | recontado desde los ✓/✗ y el JSON | VERIFICADO | — |
| 7 | results/matriz_robustez.md | Textos de «punto débil» de los 8 | coinciden con los ✗, los «al límite» (p ≥ 0,04) y las banderas | VERIFICADO | — |
| 8 | results/matriz_robustez.md | Colgantes / grupos de 1 (41/1, 136/1, 72/0, 11/4, 41/0, 146/0, 287/0, 158/1) | `tiny_flag` re-corrido | VERIFICADO | — |
| 9 | results/matriz_robustez.md | q BH 0,034 (6) y 0,377 (KH0123, KH0507); pesos % | no re-corrido; coincide con F23 y con EXPECTED (F14 ±1) | NO VERIFICADO | — |
| 10 | results/matriz_robustez.md (Lectura; texto fijo en `explore/matriz_robustez.py`) | «los que lo hacen [puntuar mejor con las sumas de Huánuco] dependen de algo frágil (el color fino en KH0494 y KH0008, el tamaño pequeño en KH0131)» | Específicos en la propia matriz: KH0494, KH0008 y **KH0507**; KH0131 tiene p_esp 0,050 (✗). La p_esp de KH0008 no depende del color (sin color sigue en 0,017) | FALSO | «… y los que lo hacen tienen un punto frágil: KH0494 pierde la especificidad sin color (p_esp 0,139) y con color grueso; a KH0008 lo distingue de sus mezclas solo el color (color grueso p 0,453; sin color p 0,535); KH0507 no resiste la corrección por comparaciones múltiples (q 0,377). KH0480 y KH0131 quedan en p_esp 0,050, justo en el umbral.» |
| 11 | results/matriz_robustez.md | Al revés KH0480 p 0,480 | sale de solo 99 de 500 mezclas evaluables (KH0321 156, KH0123 214, KH0507 145); la tabla no lo dice | INCOMPLETO | Añadir los evaluables del orden invertido en la celda o en «Cómo leer». |
| 12 | results/fichas/QU1001.md | 26 colgantes, valores, colores, grupos, sumas 800/700/800/580/148/500/500, proporciones, subsidiarias 10 y 20 | contra `quipu/huanuco.py` | VERIFICADO | — |
| 13 | results/fichas/KH0494.md | 41 cuerdas, valores, colores, grupos, sumas 679/347/321/155/241/250, estatal 1.267, local 726, proporciones, 4 de 6 | contra el sqlite | VERIFICADO | — |
| 14 | results/fichas/KH0494.md | Subsidiarias (45, 5, vacío, vacío, 3, 11, 6) | contra el sqlite; vacíos como «vacío» | VERIFICADO | — |
| 15 | results/fichas/KH0494.md, Lectura 2 | «la señal está en la estructura (F18)» | contradicho por F20 (color grueso p 0,278) y F25 (sin color p_esp 0,139) y por su propia Lectura 3 | DESACTUALIZADO | «supera 2.000 mezclas (p 0,0015) y a casi todos los modelos falsos (p_esp 0,033), pero solo con el color fino del modelo: sin color deja de ser específico (p_esp 0,139, F25).» |
| 16 | results/fichas/KH0494.md y README | mezcla por grupos «p 0,046» | matriz 0,045 (0,0455) | INCONSISTENTE (menor) | Usar «p 0,045 (matriz; 0,042–0,051 según semilla, F21)». |
| 17 | results/fichas/KH0008.md | Ventana 1–29: valores, colores, sumas 105/69/131/37/8/29, estatal 182, local 197, proporciones, 1 de 6 | contra el sqlite | VERIFICADO | — |
| 18 | results/fichas/KH0008.md | 10 vacíos (36, 43, 50, 58, 60, 69, 70 nudos omitidos, 73, 89, 125) | `value_status` en el sqlite | VERIFICADO | — |
| 19 | results/fichas/KH0008.md | 10 cuerdas T excluidas, valores y sumas vecinas (2 repiten) | recalculado | VERIFICADO | — |
| 20 | results/fichas/KH0008.md | 21 de 27 grupos fuera de la ventana y sus sumas | recalculado | VERIFICADO | — |
| 21 | results/fichas/KH0008.md | Encabezado y Lectura sin F25 | sin color pierde sus mezclas (p 0,535), aunque p_esp sigue en 0,017 | DESACTUALIZADO | Añadir a Lectura 3: «sin color deja de superar sus mezclas (p 0,535, F25); la especificidad no cambia (p_esp 0,017)». |
| 22 | results/fichas/*.md | Vacío nunca como 0 | grep en las 8 fichas | VERIFICADO | — |
| 23 | results/fichas/comparacion_5_6.md | Cifras F14 (0,076/0,007; 100 %/94 %; 0,016/0,186; 5,00/2,61; semillas; 0,289/0,689) | contra `loop/robustez_iter3.md` | VERIFICADO | — |
| 24 | results/fichas/comparacion_5_6.md | Sumas y proporciones KH0408 (28…23; 5/6) y KH0321 (5.500…4.330; 3/6), disposición contigua | contra el sqlite | VERIFICADO | — |
| 25 | README «Resultados» | 103/584, 90 con p, 13 validados, 3 con q < 0,1 (KH0408, KH0494, KH0131) | `validacion.json` y `ranking.csv` (q 0,0599) | VERIFICADO | — |
| 26 | README «Resultados» | 0,60: 40 frente a 25,8, p 0,002; 3 específicos; 6 con q < 0,1 a 2.000; control positivo 0,60/0,75; 277 y 36.394/36.396; 1.028 y 103 cuerdas; 600 fichas | F13, F22, F23, F11, F12, F2, F7, sqlite | VERIFICADO | — |
| 27 | README «Resultados» | «Sin color: KH0494, KH0008 y KH0480 dejan de ser específicos de Huánuco» | re-corrido: sin color p_esp KH0494 0,139, KH0480 0,133, **KH0008 0,017** (sigue específico; lo que pierde son sus mezclas, p 0,535) | FALSO | «Sin color, KH0494 y KH0480 dejan de ser específicos (p_esp 0,139 y 0,133) y KH0008 deja de superar sus mezclas (p 0,535; su p_esp sigue en 0,017); KH0131 sigue igual (p 0,0005, p_esp 0,050 en el límite).» |
| 28 | README «Resultados» | Título «después de 3 iteraciones del loop» | el contenido llega a F25 (iter 6) | DESACTUALIZADO | «(v2, después de 6 iteraciones del loop)». |
| 29 | README «Resultados» | KH0494: «depende del color fino y queda al límite con la mezcla por grupos» | la matriz también le marca pesos: top 5 en 0 % de las 16 combinaciones (top 10 en 94 %) | INCOMPLETO | Añadir «y no entra al top 5 con ninguna de las 16 combinaciones de pesos (top 10 en 94 %)». |
| 30 | README «Resultados» | No menciona la prueba global corregida | `validacion.json` (11:11): 9 frente a 3,8, p 0,004 (F25) | INCOMPLETO | Añadir: «Con el umbral del 5.º validado, 9 registros reales frente a 3,8 en las mezclas (p 0,004)». |
| 31 | README «Límites» | Solo menciona el color para KH0008 | F25: la especificidad de KH0494 y KH0480 depende del color fino, que la ficha declara ilustrativo; KH0480 y KH0131 tienen p_esp 0,050, no < 0,05 | INCOMPLETO | Añadir ambos límites. |
| 32 | README «Límites» | Fisher 0,072 post hoc; KH0608–KH0630 ausentes | F18, F11 | VERIFICADO | — |
| 33 | loop/FINDINGS.md F10 | «5 reales frente a 3,8 mezcladas (p 0,307)» | error de conteo hallado en F25; `validacion.json` nuevo: 9 frente a 3,8, p 0,004. F13 corrige la frase, no la cifra | DESACTUALIZADO sin nota | Nota en F10: «cifra corregida por F25: 9 frente a 3,8 (p 0,004)». Igual en `loop/STATE.md` «Solución vigente». |
| 34 | loop/FINDINGS.md F14 | «Específicos: KH0507, KH0008, KH0494, KH0480 (… 0,033 y 0,050)» | 0,050 no es < 0,05 (F22: «3, no 4»); 0,033 no está «en el límite» | INCONSISTENTE sin nota | Nota en F14: «corregido por F22: 3 específicos (KH0507, KH0008, KH0494); KH0480 en el umbral (0,050)». |
| 35 | loop/FINDINGS.md F18 | KH0494 «la señal está en la estructura» | F20 (color grueso p 0,278) y F25 (sin color p_esp 0,139) lo contradicen | INCONSISTENTE sin nota | Nota en F18: «superado por F20 y F25: KH0494 depende del color fino». |
| 36 | loop/FINDINGS.md F25 | «La especificidad de los candidatos condicionales depende del color fino»; «KH0131 resiste (p_esp 0,050)» | sin color: KH0008 0,017 y KH0131 0,050 no cambian; solo KH0494 (0,033 → 0,139) y KH0480 (0,050 → 0,133) | FALSO (generaliza de más) | «La especificidad de KH0494 y KH0480 depende del color fino; KH0008 sigue específico sin color pero pierde sus mezclas (p 0,535); KH0131 supera sus mezclas y queda en p_esp 0,050, como en v2.» |
| 37 | loop/FINDINGS.md F3 / F8 | KH0359 CONFIRMADO / cae | F3 anota el choque y F8 lo resuelve | VERIFICADO | — |
| 38 | loop/FINDINGS.md F21, F23, F24 | grupos 0,046/0,0045/0,011/0,013; corridas < 0,004; discrepancias de semilla; proporciones 5/6, 4/6, 4/6, 3/6, 2/6, 1/6 | matriz re-corrida y fichas | VERIFICADO | — |

Conteo: 38 afirmaciones · 23 verificadas · 3 falsas (#10, #27, #36) · 4 desactualizadas (#15, #21, #28, #33) · 3 inconsistentes (#16, #34, #35) · 4 incompletas (#11, #29, #30, #31) · 1 no verificada (#9).
