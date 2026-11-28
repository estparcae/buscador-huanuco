# Verificación iter 3 · 28-nov-2026

Estados: VERIFICADO · FALSO · SIN FUENTE · DESACTUALIZADO · NO VERIFICABLE (desde la sesión).
worldhistorycommons.org no resuelve desde la sesión (está fuera de la red permitida): la página del extracto en inglés solo se leyó a través de los fragmentos del buscador.

## H22 · Fuente documental del modelo

| # | Afirmación | Estado | Fuente / corrección |
|---|---|---|---|
| 1 | El testimonio de 1549 sobre «lo que daban al Inca», leído de un quipu, es de la visita de Juan de Mori y Hernando Alonso Malpartida (no de Ortiz de Zúñiga) | VERIFICADO | Histórica PUCP cita «Mori y Malpartida [1549] 1967», visitadores nombrados por La Gasca; World History Commons, «Report of the General Inspection of the Chupaychu» (1549, el escribano escribe a partir de la lectura de un quipu). La visita de Íñigo Ortiz de Zúñiga es de 1562, casa por casa |
| 2 | Transcripción publicada por Helmer en la *Revista del Archivo Nacional del Perú* | FALSO | Marie Helmer, «La visitación de los yndios chupachos: Inka et encomendero, 1549», *Travaux de l'Institut Français d'Études Andines* 5 (1955–1956): 3–50, Lima/París. Una bibliografía cita «5: 350» y otra «vol. I»: hay que confirmar volumen y páginas en el catálogo del IFEA. Se reimprimió en Ortiz de Zúñiga, *Visita de la provincia de León de Huánuco en 1562*, t. I (Huánuco, Universidad Hermilio Valdizán, 1967; ed. John V. Murra), de ahí la cita «[1549] 1967». La Revista del Archivo Nacional publicó antes transcripciones de la visita de los chupachu, según un resultado del buscador (no se comprobó cuáles) |
| 3 | Ortiz de Zúñiga 1562, publicada en 1967–1972 con edición de Murra | VERIFICADO (de memoria y por citas secundarias) | t. I 1967, t. II 1972, Universidad Nacional Hermilio Valdizán, Huánuco |
| 4 | «John V. Murra: estudio de la mit'a y las waranqas» | VERIFICADO (título) | Murra, J. V. 1982. «The Mit'a Obligations of Ethnic Groups to the Inka State», en G. Collier, R. Rosaldo y J. Wirth (eds.), *The Inca and Aztec States 1400–1800*, Academic Press (pp. 237–262, de memoria). Es el ensayo que cita la página de World History Commons |
| 5 | Docstring de `quipu/huanuco.py` y F9: «visita de 1549 = Mori y Malpartida; Ortiz es de 1562 (pendiente, H22)» | VERIFICADO → cerrar | Reemplazar «pendiente de verificar (H22)» por: «Mori y Malpartida 1549, en Helmer 1955–56 (Travaux IFEA 5) y reimpresa en Ortiz de Zúñiga 1967, t. I; lista de servicios según Murra 1982» |
| 6 | «4.000 = cuatro waranqas» (bases) / «4 huarangas» (diapositiva 2) | SIN FUENTE verificada | El testimonio (cuerdas 1–23 del deck) no da ningún total de 4.000. La organización en 4 waranqas viene de Murra o del deck. «Dos a cada lado del Huallaga» no se pudo comprobar desde la sesión. El modelo suma 2.000 + 1.880 = 3.880, no 4.000; el 4.000 de la diapositiva 7 (1500 → 2000 → 4000) no sale de los valores |

## Modelo QU1001 frente al testimonio (deck, diapositivas 3–5)

| Cuerda del modelo | Modelo | Testimonio | Estado |
|---|---|---|---|
| 1–6 | 400, 400, 150, 150, 200, 200 | paredes 400, chácaras del Cuzco 400, yanaconas de Huayna Capac 150, guarda del cuerpo de Topa Inca 150, Chachapoyas 200, Quito 200 | coincide |
| 3.1, 4.1 | subsidiarias 10 y 20 | no aparecen | SIN FUENTE en el testimonio (es una decisión de la reconstrucción) |
| 7 | 120 | oro: «de cada cient indios hechaban tres» (una proporción, no un número) | INFERENCIA: 120 = 3 % de 4.000 |
| 8 | 60 | plata: «60 y 60» | DISCREPANCIA: el testimonio da 120 (o dos cuerdas de 60); el modelo pone una de 60 |
| 9–13 | 120, 60, 400, 40, 240 | plumas 120, miel 60, cumbi 400, tintoreros 40, ganado 240 | coincide |
| 14–17 | 40, 40, 40, 60 | maíz 40, ají 40, sal «60, 40 o 50» (en el extracto inglés: 60, a veces 45), coca 60 | sal: se eligió 40 entre varias cifras |
| 18–21 | 40 ×4 | cazadores, zapateros, carpinteros, olleros: 40 cada uno | coincide |
| 22–24 (grupo 5) | 68, 40, 40 | tabla de la diapositiva 5: tambo 68, cargadores 80, guardas de vírgenes 40 | DISCREPANCIA: no está el 80 de los cargadores (si se partió en 40 + 40, faltan las vírgenes); además estas filas no están entre las cuerdas 1–23 del testimonio |
| 25–26 | 500, 500 | cuerdas 22–23 del testimonio: guerra y hamacas 500, sembrar sus tierras 500 | coincide en valor; cambia la posición (23 servicios → 26 cuerdas) |

## Documentos v2 (README, results/top.md, FINDINGS F5–F10, visor)

| # | Dónde | Afirmación | Estado | Corrección |
|---|---|---|---|---|
| 7 | README «Uso del corpus» | «584 registros con cuerdas, de 583 fichas QU» | FALSO | 584 registros KH de **580** fichas QU (4 QU tienen dos KH: QU0073, QU0075, QU0174, QU0229). La edición Medium tiene 600 fichas en `quipu` (VERIFICADO) |
| 8 | README «Cómo correrlo» | `--reps 200 # ~1,5 min` | DESACTUALIZADO | Los resultados publicados usan 500 mezclas (el default de `run.py`). Con 200 no se reproducen los p. Poner `--reps 500` o quitar la opción, y medir el tiempo de nuevo |
| 9 | Visor «Lectura», F10, top.md | «el corpus en conjunto no muestra más estructuras tipo Huánuco que el azar» | FALSO como afirmación general | `validacion.json`: con umbrales fijos hay exceso, 0,55: 75 frente a 47,9 (p 0,002); 0,60: 40 frente a 25,8 (p 0,002); 0,65: 12 frente a 6,9 (p 0,006); 0,70: 1 frente a 1,4 (p 0,87). Con el umbral del puesto 20, Huánuco tiene exceso 7,2. Solo con el umbral del 5.º puesto no hay exceso (5 frente a 3,8, p 0,307). Corrección: «Hay más coincidencias reales que mezcladas, pero los modelos falsos dan el mismo exceso (4,6–9,2): es una regularidad general de orden, no algo propio de Huánuco» |
| 10 | top.md / pitch | top 5 «validado» | Precisar | Ningún registro del top 5 tiene q < 0,1 (q entre 0,109 y 0,324). Los 3 con q < 0,1 (KH0408 q 0,060, KH0494, KH0131) están fuera del top 5. Hay que decirlo explícitamente |
| 11 | F10, top.md, visor | 103 evaluados de 584; p en 90; 13 con mezclas insuficientes; 13 con p < 0,05; 3 con q < 0,1; p global 0,307; Huánuco 12.º de 21 (20 controles + Huánuco); excesos 4,6–9,2 | VERIFICADO | coincide con `validacion.json` y `ranking.csv` |
| 12 | F10 | p del top: KH0008 0,007, KH0358 0,042, KH0123 0,034, KH0536 0,038, KH0480 0,007, KH0168 0,026 | VERIFICADO | — |
| 13 | README | 1.028 cuerdas no colgantes y 103 con grupo 0 excluidas | VERIFICADO | coincide con F2 y F7 |
| 14 | README | modelo (800 + 700) + 500 = 2.000; (800 + 580) + 500 = 1.880; grupo 5 fuera | VERIFICADO | coincide con `huanuco.py` y con las bases («2.000 y 1.880») |
| 15 | top.md / visor | KH0480 como candidato independiente | Precisar | F9: KH0479–KH0482 son un solo objeto (VA 42607). Decirlo en la tarjeta |
| 16 | F5 | «pasan al Escéptico de la iter 3 (con las 179 permutaciones completas)» | SIN FUENTE | 6 sumas con 800 y 500 repetidos dan 6!/(2!·2!) = 180 órdenes, 179 sin contar el original. La cifra cuadra, pero no hay resultado de la iter 3 |
