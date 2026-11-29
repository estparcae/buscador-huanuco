# Fase 6 · Estructura de sumas y quipus en conjunto

Script: `v3/sumas.py` (semilla 1549). Solo corpus Open Quipu. Tiempo: 368 s (parte 1 70 s, parte 2 13 s, LR 285 s).

## Pruebas declaradas

**Parte 1 · grafo de relaciones de suma (por registro).**
- Unidad: registro KH. Colgantes = cuerdas de nivel 1 de `quipu/load.py` (sin no colgantes ni grupo 0), en orden registrado.
- Objetivos: toda cuerda del registro con valor ≥ 10 (cualquier nivel: colgantes, subsidiarias, nivel < 0, cuerdas superiores T, TPA, M…, grupo 0).
- Relación: el valor del objetivo es igual (exacto; ±2 % como sensibilidad) a la suma de una corrida contigua de ≥ 2 colgantes, sin vacíos, con ≥ 2 valores distintos de cero, que no contiene al objetivo. Un grupo registrado completo es una corrida; se informa aparte cuántas relaciones caen sobre grupos completos.
- Profundidad: un objetivo explicado tiene profundidad 1 + la mayor profundidad de los colgantes de su corrida (los colgantes no explicados valen 0). 1 = suma simple, 2 = suma de subtotales, 3 = subtotal → bloque → total. Como los sumandos son menores que el total, el grafo no tiene ciclos.
- Estadísticos: R = número de objetivos explicados (exacto); D = profundidad máxima. Jerarquía: estadístico lexicográfico (D, R).
- Nulo: 200 mezclas dentro del registro de los valores de los colgantes de nivel 1 (las demás cuerdas, incluidas las superiores, quedan fijas). p = (1 + mezclas ≥ real) / 201.
- Registros evaluados: ≥ 4 colgantes con valor. BH sobre p_jerarquía y sobre p_R; significativo si q < 0,1.
- Corpus: suma de R, registros con D ≥ 2 y con D ≥ 3, real frente a la distribución de las 200 réplicas conjuntas.

**Parte 2 · conjuntos que el corpus vincula.**
- Vínculos (siempre mismo museo en Medium): (a) mismo número de museo normalizado (sin sufijo de una letra: 31.37.2.a = 31.37.2.b) o la misma ficha QU; (b) mismo lote: número con puntos de ≥ 3 partes sin la última (64.19.1.2 ~ 64.19.1.3), o mismas letras de catálogo, misma procedencia y números a ≤ 25 (VA47069 ~ VA47092); (c) nota explícita: una frase de las notas que nombra a otro quipu (AS/UR) junto a attach/tied/joined/linked/connected/associated/match/wrapped/rolled together/same museum number/part of a set/stored with. Números de museo vacíos, «unnumbered», «s/n» o «none» no vinculan.
- Conjuntos: pares vinculados directamente y tríos conexos (≥ 2 vínculos entre los tres).
- Total de un quipu: suma de sus colgantes de nivel 1 con valor; se usa solo con ≥ 3 valores y ≤ 30 % de vacíos.
- S1 (pares): mayor/menor = 2000/1880 ± 2 %.
- S2 (pares): mayor/menor = una razón de bloques del modelo ± 2 %: 2000:1880, 1500:1380, 1500:500, 1380:500.
- S3 (pares y tríos): la suma de los totales = 1, 2 o 4 × 10^k ± 2 % (1000, 2000, 4000 a cualquier escala).
- S4 (tríos): el total de un miembro = suma de los otros dos ± 2 % (total = bloque + bloque entre quipus).
- S5 (tríos): algún par del trío cumple S1.
- Nulo: conjuntos al azar del mismo tamaño del mismo museo (corpus entero si el museo tiene < 10 quipus con total), 1000 sorteos; p de un conjunto que encaja = (1 + sorteos que encajan) / 1001. Corpus: número de conjuntos que encajan frente a 1000 réplicas conjuntas.
- LR: LR v3 (variante original, universo principal κ = 150 con color, K = 4) de cada miembro; LR del conjunto concatenado en orden KH (grupos separados) solo para los conjuntos que encajan, los lotes citados en FINDINGS y los que tienen un miembro del top 10 (por tiempo).

## Parte 1 · relaciones de suma

Registros evaluados: 534.

| Medida | Real | Mezclas (media) | Mezclas p95 | p |
|---|---|---|---|---|
| R_total | 7966 | 6946,2 | 7103,2 | 0,005 |
| R_total_2pct | 10865 | 9752,5 | 9919,1 | 0,005 |
| registros_D>=2 | 259 | 235,0 | 245,0 | 0,005 |
| registros_D>=3 | 180 | 151,3 | 160,0 | 0,005 |

Registros con jerarquía significativa (BH q < 0,1 sobre p_jerarquía): **0**. Con más relaciones que sus mezclas (q_R < 0,1): **0**.

| KH | Procedencia | Colgantes | R (mezclas) | D (mezclas) | Grupo completo | p_jer | q_jer | p_R | q_R | R ±2 % (mezclas) |
|---|---|---|---|---|---|---|---|---|---|---|
| — | ninguno | | | | | | | | | |

## Parte 2 · conjuntos vinculados por el corpus

Vínculos: 875 pares (mismo museo). Conjuntos evaluables (todos con total): 617 pares y 3483 tríos.

| Prueba | Conjuntos | Encajan (real) | Nulo (media) | Nulo p95 | p |
|---|---|---|---|---|---|
| S1 | 617 | 11 | 6,53 | 11,0 | 0,062 |
| S2 | 617 | 26 | 22,40 | 30,0 | 0,255 |
| S3 | 4100 | 155 | 185,64 | 207,0 | 0,990 |
| S4 | 3483 | 58 | 47,97 | 60,0 | 0,094 |
| S5 | 3483 | 133 | 98,02 | 114,0 | 0,001 |

Conjuntos que encajan en al menos una prueba: 358; con q < 0,1 en alguna: 0.

| Miembros | Totales | Pruebas que cumple (p; q) | Motivo del vínculo | LR v3 miembros (puesto) | LR conjunto |
|---|---|---|---|---|---|
| KH0147 + KH0451 | 6646 + 6301 = 12947 | S1 (0,006; 0,890), S2 (0,029; 1,000) | mismo lote (rango de catálogo) | KH0147: -23,14 (165), KH0451: -152,61 (239) | -22,65 |
| KH0177 + KH0458 | 200 + 187 = 387 | S1 (0,006; 0,890), S2 (0,043; 1,000) | mismo lote (rango de catálogo) | KH0177: — (—), KH0458: — (—) | — |
| KH0124 + KH0480 | 424 + 401 = 825 | S1 (0,007; 0,890), S2 (0,040; 1,000) | mismo lote (rango de catálogo) | KH0124: — (—), KH0480: 0,41 (8) | 0,33 |
| KH0130 + KH0157 + KH0158 | 556 + 440 + 127 = 1123 | S4 (0,007; 1,000) | mismo lote (rango de catálogo); mismo número de museo | KH0130: — (—), KH0157: -13,58 (102), KH0158: — (—) | -8,26 |
| KH0072 + KH0074 + KH0075 | 28 + 484 + 453 = 965 | S4 (0,008; 1,000), S5 (0,032; 1,000) | misma ficha QU; mismo número de museo; nota explícita | KH0072: — (—), KH0074: — (—), KH0075: — (—) | -24,86 |
| KH0113 + KH0141 + KH0166 | 787 + 2875 + 2118 = 5780 | S4 (0,009; 1,000) | mismo lote (rango de catálogo) | KH0113: -9,95 (72), KH0141: -12,40 (90), KH0166: — (—) | -5,01 |
| KH0070 + KH0071 + KH0073 | 81 + 53 + 134 = 268 | S4 (0,010; 1,000) | nota explícita | KH0070: — (—), KH0071: — (—), KH0073: -17,67 (129) | -10,32 |
| KH0147 + KH0167 + KH0450 | 6646 + 146 + 6511 = 13303 | S4 (0,010; 1,000) | mismo lote (rango de catálogo) | KH0147: -23,14 (165), KH0167: — (—), KH0450: -20,63 (153) | -8,76 |
| KH0151 + KH0166 + KH0177 | 1961 + 2118 + 200 = 4279 | S4 (0,010; 1,000), S5 (0,032; 1,000) | mismo lote (rango de catálogo) | KH0151: — (—), KH0166: — (—), KH0177: — (—) | -7,92 |
| KH0074 + KH0075 | 484 + 453 = 937 | S1 (0,011; 0,890), S2 (0,033; 1,000) | misma ficha QU; mismo número de museo; nota explícita | KH0074: — (—), KH0075: — (—) | -29,28 |
| KH0157 + KH0179 | 440 + 419 = 859 | S1 (0,011; 0,890), S2 (0,048; 1,000) | mismo lote (rango de catálogo) | KH0157: -13,58 (102), KH0179: — (—) | -14,02 |
| KH0117 + KH0129 + KH0141 | 15196 + 12045 + 2875 = 30116 | S4 (0,011; 1,000) | mismo lote (rango de catálogo) | KH0117: — (—), KH0129: -4,48 (30), KH0141: -12,40 (90) | -5,91 |
| KH0117 + KH0137 + KH0162 | 15196 + 15647 + 624 = 31467 | S4 (0,011; 1,000) | mismo lote (rango de catálogo) | KH0117: — (—), KH0137: -61,32 (221), KH0162: — (—) | -14,01 |
| KH0117 + KH0137 + KH0188 | 15196 + 15647 + 400 = 31243 | S4 (0,011; 1,000) | mismo lote (rango de catálogo) | KH0117: — (—), KH0137: -61,32 (221), KH0188: -4,89 (33) | -5,81 |
| KH0123 + KH0129 + KH0137 | 27754 + 12045 + 15647 = 55446 | S4 (0,011; 1,000) | mismo lote (rango de catálogo) | KH0123: -13,99 (108), KH0129: -4,48 (30), KH0137: -61,32 (221) | -7,10 |
| KH0179 + KH0461 + KH0474 | 419 + 1667 + 1269 = 3355 | S4 (0,011; 1,000) | mismo lote (rango de catálogo) | KH0179: — (—), KH0461: -19,72 (144), KH0474: -135,95 (238) | -14,63 |
| KH0151 + KH0166 | 1961 + 2118 = 4079 | S1 (0,012; 0,890), S2 (0,039; 1,000), S3 (0,049; 1,000) | mismo lote (rango de catálogo) | KH0151: — (—), KH0166: — (—) | -13,15 |
| KH0036 + KH0039 + KH0040 | 107 + 83 + 188 = 378 | S4 (0,012; 1,000) | mismo número de museo; nota explícita | KH0036: -5,01 (36), KH0039: — (—), KH0040: — (—) | -9,34 |
| KH0037 + KH0038 + KH0040 | 22 + 212 + 188 = 422 | S4 (0,012; 1,000) | mismo número de museo; nota explícita | KH0037: -19,10 (139), KH0038: -17,74 (130), KH0040: — (—) | -17,14 |
| KH0070 + KH0071 + KH0072 | 81 + 53 + 28 = 162 | S4 (0,012; 1,000) | nota explícita | KH0070: — (—), KH0071: — (—), KH0072: — (—) | -13,83 |
| KH0129 + KH0168 + KH0179 | 12045 + 12286 + 419 = 24750 | S4 (0,012; 1,000) | mismo lote (rango de catálogo) | KH0129: -4,48 (30), KH0168: 0,74 (5), KH0179: — (—) | -5,63 |
| KH0131 + KH0154 + KH0188 | 4793 + 4354 + 400 = 9547 | S4 (0,012; 1,000) | mismo lote (rango de catálogo) | KH0131: -37,51 (196), KH0154: — (—), KH0188: -4,89 (33) | -6,45 |
| KH0188 + KH0461 + KH0474 | 400 + 1667 + 1269 = 3336 | S4 (0,012; 1,000) | mismo lote (rango de catálogo) | KH0188: -4,89 (33), KH0461: -19,72 (144), KH0474: -135,95 (238) | -6,62 |
| KH0121 + KH0149 | 2287 + 2438 = 4725 | S1 (0,013; 0,890), S2 (0,041; 1,000) | mismo lote (rango de catálogo) | KH0121: — (—), KH0149: -41,89 (203) | -9,80 |
| KH0160 + KH0456 | 8148 + 8810 = 16958 | S1 (0,013; 0,890), S2 (0,032; 1,000) | mismo lote (rango de catálogo) | KH0160: -24,08 (170), KH0456: — (—) | -21,96 |
| KH0179 + KH0188 | 419 + 400 = 819 | S1 (0,013; 0,890), S2 (0,043; 1,000) | mismo lote (rango de catálogo) | KH0179: — (—), KH0188: -4,89 (33) | -5,16 |
| KH0117 + KH0123 + KH0168 | 15196 + 27754 + 12286 = 55236 | S4 (0,013; 1,000) | mismo lote (rango de catálogo) | KH0117: — (—), KH0123: -13,99 (108), KH0168: 0,74 (5) | -7,95 |
| KH0130 + KH0162 + KH0178 | 556 + 624 + 73 = 1253 | S4 (0,013; 1,000) | mismo lote (rango de catálogo) | KH0130: — (—), KH0162: — (—), KH0178: — (—) | -50,08 |
| KH0131 + KH0154 + KH0157 | 4793 + 4354 + 440 = 9587 | S4 (0,013; 1,000) | mismo lote (rango de catálogo) | KH0131: -37,51 (196), KH0154: — (—), KH0157: -13,58 (102) | -15,77 |
| KH0117 + KH0137 + KH0177 | 15196 + 15647 + 200 = 31043 | S4 (0,014; 1,000) | mismo lote (rango de catálogo) | KH0117: — (—), KH0137: -61,32 (221), KH0177: — (—) | -18,55 |
| KH0119 + KH0151 + KH0461 | 290 + 1961 + 1667 = 3918 | S4 (0,014; 1,000) | mismo lote (rango de catálogo) | KH0119: — (—), KH0151: — (—), KH0461: -19,72 (144) | -12,52 |
| KH0129 + KH0168 + KH0177 | 12045 + 12286 + 200 = 24531 | S4 (0,014; 1,000) | mismo lote (rango de catálogo) | KH0129: -4,48 (30), KH0168: 0,74 (5), KH0177: — (—) | -5,77 |
| KH0130 + KH0158 + KH0179 | 556 + 127 + 419 = 1102 | S4 (0,014; 1,000) | mismo lote (rango de catálogo) | KH0130: — (—), KH0158: — (—), KH0179: — (—) | — |
| KH0151 + KH0166 + KH0458 | 1961 + 2118 + 187 = 4266 | S4 (0,014; 1,000), S5 (0,029; 1,000) | mismo lote (rango de catálogo) | KH0151: — (—), KH0166: — (—), KH0458: — (—) | -2,69 |
| KH0158 + KH0458 + KH0486 | 127 + 187 + 59 = 373 | S4 (0,014; 1,000) | mismo lote (rango de catálogo) | KH0158: — (—), KH0458: — (—), KH0486: — (—) | -20,94 |
| KH0116 + KH0125 + KH0437 | 641 + 975 + 1627 = 3243 | S4 (0,015; 1,000) | mismo lote (rango de catálogo) | KH0116: — (—), KH0125: — (—), KH0437: -18,44 (135) | -15,57 |
| KH0117 + KH0119 + KH0137 | 15196 + 290 + 15647 = 31133 | S4 (0,015; 1,000) | mismo lote (rango de catálogo) | KH0117: — (—), KH0119: — (—), KH0137: -61,32 (221) | -20,14 |
| KH0124 + KH0480 + KH0482 | 424 + 401 + 1104 = 1929 | S5 (0,015; 1,000) | mismo lote (rango de catálogo); mismo número de museo; nota explícita | KH0124: — (—), KH0480: 0,41 (8), KH0482: — (—) | 0,49 |
| KH0129 + KH0168 + KH0188 | 12045 + 12286 + 400 = 24731 | S4 (0,015; 1,000) | mismo lote (rango de catálogo) | KH0129: -4,48 (30), KH0168: 0,74 (5), KH0188: -4,89 (33) | -3,33 |
| KH0132 + KH0155 + KH0437 | 5566 + 3977 + 1627 = 11170 | S4 (0,015; 1,000) | mismo lote (rango de catálogo) | KH0132: — (—), KH0155: — (—), KH0437: -18,44 (135) | -18,90 |
| KH0154 + KH0178 + KH0457 | 4354 + 73 + 4260 = 8687 | S4 (0,015; 1,000) | mismo lote (rango de catálogo) | KH0154: — (—), KH0178: — (—), KH0457: — (—) | -10,99 |
| KH0158 + KH0177 + KH0181 | 127 + 200 + 325 = 652 | S4 (0,015; 1,000) | mismo lote (rango de catálogo) | KH0158: — (—), KH0177: — (—), KH0181: — (—) | -14,17 |
| KH0162 + KH0177 + KH0179 | 624 + 200 + 419 = 1243 | S4 (0,015; 1,000) | mismo lote (rango de catálogo); mismo número de museo | KH0162: — (—), KH0177: — (—), KH0179: — (—) | — |
| KH0178 + KH0181 + KH0188 | 73 + 325 + 400 = 798 | S4 (0,015; 1,000) | mismo lote (rango de catálogo) | KH0178: — (—), KH0181: — (—), KH0188: -4,89 (33) | -2,77 |
| KH0036 + KH0037 + KH0039 | 107 + 22 + 83 = 212 | S4 (0,016; 1,000) | mismo número de museo; nota explícita | KH0036: -5,01 (36), KH0037: -19,10 (139), KH0039: — (—) | -5,97 |
| KH0112 + KH0161 + KH0172 | 15505 + 19077 + 3846 = 38428 | S4 (0,016; 1,000) | mismo lote (rango de catálogo) | KH0112: -20,16 (148), KH0161: -113,10 (235), KH0172: -7,11 (51) | -7,82 |
| KH0119 + KH0129 + KH0168 | 290 + 12045 + 12286 = 24621 | S4 (0,016; 1,000) | mismo lote (rango de catálogo) | KH0119: — (—), KH0129: -4,48 (30), KH0168: 0,74 (5) | -2,27 |
| KH0123 + KH0137 + KH0168 | 27754 + 15647 + 12286 = 55687 | S4 (0,016; 1,000) | mismo lote (rango de catálogo) | KH0123: -13,99 (108), KH0137: -61,32 (221), KH0168: 0,74 (5) | -2,69 |
| KH0157 + KH0166 + KH0179 | 440 + 2118 + 419 = 2977 | S5 (0,016; 1,000) | mismo lote (rango de catálogo) | KH0157: -13,58 (102), KH0166: — (—), KH0179: — (—) | -15,01 |
| KH0158 + KH0177 + KH0178 | 127 + 200 + 73 = 400 | S3 (0,044; 1,000), S4 (0,016; 1,000) | mismo lote (rango de catálogo); mismo número de museo | KH0158: — (—), KH0177: — (—), KH0178: — (—) | -47,66 |
| KH0160 + KH0456 + KH0467 | 8148 + 8810 + 753 = 17711 | S4 (0,016; 1,000), S5 (0,032; 1,000) | mismo lote (rango de catálogo) | KH0160: -24,08 (170), KH0456: — (—), KH0467: -71,44 (227) | -8,78 |
| KH0167 + KH0450 + KH0451 | 146 + 6511 + 6301 = 12958 | S4 (0,016; 1,000) | mismo lote (rango de catálogo); mismo número de museo | KH0167: — (—), KH0450: -20,63 (153), KH0451: -152,61 (239) | -17,88 |
| KH0492 + KH0495 + KH0504 | 24438 + 31 + 23969 = 48438 | S4 (0,016; 1,000) | mismo número de museo; nota explícita | KH0492: -21,25 (156), KH0495: — (—), KH0504: -10,21 (76) | -3,24 |
| KH0119 + KH0162 + KH0181 | 290 + 624 + 325 = 1239 | S4 (0,017; 1,000) | mismo lote (rango de catálogo) | KH0119: — (—), KH0162: — (—), KH0181: — (—) | -7,79 |
| KH0129 + KH0168 + KH0458 | 12045 + 12286 + 187 = 24518 | S4 (0,017; 1,000) | mismo lote (rango de catálogo) | KH0129: -4,48 (30), KH0168: 0,74 (5), KH0458: — (—) | -4,52 |
| KH0157 + KH0158 + KH0460 | 440 + 127 + 562 = 1129 | S4 (0,017; 1,000) | mismo lote (rango de catálogo); mismo número de museo | KH0157: -13,58 (102), KH0158: — (—), KH0460: -18,42 (134) | -3,62 |
| KH0479 + KH0480 + KH0481 | 439 + 401 + 36 = 876 | S4 (0,017; 1,000) | mismo número de museo; nota explícita | KH0479: -10,64 (77), KH0480: 0,41 (8), KH0481: — (—) | -0,27 |
| KH0117 + KH0137 + KH0179 | 15196 + 15647 + 419 = 31262 | S4 (0,018; 1,000) | mismo lote (rango de catálogo) | KH0117: — (—), KH0137: -61,32 (221), KH0179: — (—) | -19,90 |
| KH0119 + KH0158 + KH0179 | 290 + 127 + 419 = 836 | S4 (0,018; 1,000) | mismo lote (rango de catálogo) | KH0119: — (—), KH0158: — (—), KH0179: — (—) | — |
| KH0129 + KH0168 + KH0178 | 12045 + 12286 + 73 = 24404 | S4 (0,018; 1,000) | mismo lote (rango de catálogo) | KH0129: -4,48 (30), KH0168: 0,74 (5), KH0178: — (—) | -3,06 |
| KH0129 + KH0168 + KH0181 | 12045 + 12286 + 325 = 24656 | S4 (0,018; 1,000) | mismo lote (rango de catálogo) | KH0129: -4,48 (30), KH0168: 0,74 (5), KH0181: — (—) | -5,70 |
| KH0151 + KH0158 + KH0166 | 1961 + 127 + 2118 = 4206 | S4 (0,018; 1,000), S5 (0,026; 1,000) | mismo lote (rango de catálogo) | KH0151: — (—), KH0158: — (—), KH0166: — (—) | -9,88 |
| KH0157 + KH0179 + KH0181 | 440 + 419 + 325 = 1184 | S5 (0,018; 1,000) | mismo lote (rango de catálogo) | KH0157: -13,58 (102), KH0179: — (—), KH0181: — (—) | -14,69 |
| KH0162 + KH0178 + KH0460 | 624 + 73 + 562 = 1259 | S4 (0,018; 1,000) | mismo lote (rango de catálogo) | KH0162: — (—), KH0178: — (—), KH0460: -18,42 (134) | -1,28 |
| KH0117 + KH0123 + KH0129 | 15196 + 27754 + 12045 = 54995 | S4 (0,019; 1,000) | mismo lote (rango de catálogo) | KH0117: — (—), KH0123: -13,99 (108), KH0129: -4,48 (30) | -6,38 |
| KH0117 + KH0141 + KH0168 | 15196 + 2875 + 12286 = 30357 | S4 (0,019; 1,000) | mismo lote (rango de catálogo) | KH0117: — (—), KH0141: -12,40 (90), KH0168: 0,74 (5) | -8,55 |
| KH0131 + KH0141 + KH0151 | 4793 + 2875 + 1961 = 9629 | S4 (0,020; 1,000) | mismo lote (rango de catálogo) | KH0131: -37,51 (196), KH0141: -12,40 (90), KH0151: — (—) | -13,42 |
| KH0141 + KH0151 + KH0166 | 2875 + 1961 + 2118 = 6954 | S5 (0,020; 1,000) | mismo lote (rango de catálogo) | KH0141: -12,40 (90), KH0151: — (—), KH0166: — (—) | -12,65 |
| KH0157 + KH0179 + KH0457 | 440 + 419 + 4260 = 5119 | S5 (0,020; 1,000) | mismo lote (rango de catálogo) | KH0157: -13,58 (102), KH0179: — (—), KH0457: — (—) | -15,01 |
| KH0179 + KH0188 + KH0474 | 419 + 400 + 1269 = 2088 | S5 (0,020; 1,000) | mismo lote (rango de catálogo) | KH0179: — (—), KH0188: -4,89 (33), KH0474: -135,95 (238) | -5,75 |
| KH0130 + KH0177 + KH0458 | 556 + 200 + 187 = 943 | S5 (0,021; 1,000) | mismo lote (rango de catálogo) | KH0130: — (—), KH0177: — (—), KH0458: — (—) | — |
| KH0131 + KH0154 + KH0179 | 4793 + 4354 + 419 = 9566 | S4 (0,021; 1,000) | mismo lote (rango de catálogo) | KH0131: -37,51 (196), KH0154: — (—), KH0179: — (—) | -20,56 |
| KH0129 + KH0151 + KH0166 | 12045 + 1961 + 2118 = 16124 | S5 (0,022; 1,000) | mismo lote (rango de catálogo) | KH0129: -4,48 (30), KH0151: — (—), KH0166: — (—) | -5,18 |
| KH0137 + KH0179 + KH0188 | 15647 + 419 + 400 = 16466 | S5 (0,022; 1,000) | mismo lote (rango de catálogo) | KH0137: -61,32 (221), KH0179: — (—), KH0188: -4,89 (33) | -6,15 |
| KH0124 + KH0155 + KH0480 | 424 + 3977 + 401 = 4802 | S5 (0,023; 1,000) | mismo lote (rango de catálogo) | KH0124: — (—), KH0155: — (—), KH0480: 0,41 (8) | -0,12 |
| KH0151 + KH0166 + KH0486 | 1961 + 2118 + 59 = 4138 | S5 (0,023; 1,000) | mismo lote (rango de catálogo) | KH0151: — (—), KH0166: — (—), KH0486: — (—) | -9,01 |
| KH0157 + KH0158 + KH0179 | 440 + 127 + 419 = 986 | S3 (0,054; 1,000), S5 (0,023; 1,000) | mismo lote (rango de catálogo); mismo número de museo | KH0157: -13,58 (102), KH0158: — (—), KH0179: — (—) | -13,74 |
| KH0157 + KH0159 + KH0179 | 440 + 362158 + 419 = 363017 | S5 (0,023; 1,000) | mismo lote (rango de catálogo) | KH0157: -13,58 (102), KH0159: -102,29 (234), KH0179: — (—) | -15,61 |
| KH0159 + KH0177 + KH0458 | 362158 + 200 + 187 = 362545 | S5 (0,023; 1,000) | mismo lote (rango de catálogo) | KH0159: -102,29 (234), KH0177: — (—), KH0458: — (—) | -44,64 |
| KH0177 + KH0181 + KH0458 | 200 + 325 + 187 = 712 | S5 (0,023; 1,000) | mismo lote (rango de catálogo) | KH0177: — (—), KH0181: — (—), KH0458: — (—) | -9,82 |
| KH0178 + KH0179 + KH0188 | 73 + 419 + 400 = 892 | S5 (0,023; 1,000) | misma ficha QU; mismo lote (rango de catálogo); mismo número de museo | KH0178: — (—), KH0179: — (—), KH0188: -4,89 (33) | -5,83 |
| KH0492 + KH0496 + KH0504 | 24438 + 694 + 23969 = 49101 | S4 (0,023; 1,000) | mismo número de museo; nota explícita | KH0492: -21,25 (156), KH0496: — (—), KH0504: -10,21 (76) | -4,96 |
| KH0112 + KH0147 + KH0451 | 15505 + 6646 + 6301 = 28452 | S5 (0,024; 1,000) | mismo lote (rango de catálogo) | KH0112: -20,16 (148), KH0147: -23,14 (165), KH0451: -152,61 (239) | -20,73 |
| KH0124 + KH0480 + KH0483 | 424 + 401 + 76343 = 77168 | S5 (0,024; 1,000) | mismo lote (rango de catálogo) | KH0124: — (—), KH0480: 0,41 (8), KH0483: — (—) | -1,43 |
| KH0147 + KH0451 + KH0452 | 6646 + 6301 + 73 = 13020 | S5 (0,024; 1,000) | mismo lote (rango de catálogo); nota explícita | KH0147: -23,14 (165), KH0451: -152,61 (239), KH0452: — (—) | -24,50 |
| KH0151 + KH0166 + KH0178 | 1961 + 2118 + 73 = 4152 | S5 (0,024; 1,000) | mismo lote (rango de catálogo) | KH0151: — (—), KH0166: — (—), KH0178: — (—) | -10,75 |
| KH0151 + KH0166 + KH0181 | 1961 + 2118 + 325 = 4404 | S5 (0,024; 1,000) | mismo lote (rango de catálogo) | KH0151: — (—), KH0166: — (—), KH0181: — (—) | -14,04 |
| KH0154 + KH0177 + KH0458 | 4354 + 200 + 187 = 4741 | S5 (0,024; 1,000) | mismo lote (rango de catálogo) | KH0154: — (—), KH0177: — (—), KH0458: — (—) | -5,66 |
| KH0160 + KH0180 + KH0456 | 8148 + 269 + 8810 = 17227 | S5 (0,024; 1,000) | mismo lote (rango de catálogo) | KH0160: -24,08 (170), KH0180: — (—), KH0456: — (—) | -12,69 |
| KH0177 + KH0178 + KH0458 | 200 + 73 + 187 = 460 | S5 (0,024; 1,000) | mismo lote (rango de catálogo); mismo número de museo | KH0177: — (—), KH0178: — (—), KH0458: — (—) | -72,73 |
| KH0179 + KH0181 + KH0188 | 419 + 325 + 400 = 1144 | S5 (0,024; 1,000) | mismo lote (rango de catálogo) | KH0179: — (—), KH0181: — (—), KH0188: -4,89 (33) | -2,46 |
| KH0124 + KH0437 + KH0480 | 424 + 1627 + 401 = 2452 | S5 (0,025; 1,000) | mismo lote (rango de catálogo) | KH0124: — (—), KH0437: -18,44 (135), KH0480: 0,41 (8) | -0,16 |
| KH0129 + KH0168 + KH0486 | 12045 + 12286 + 59 = 24390 | S4 (0,025; 1,000) | mismo lote (rango de catálogo) | KH0129: -4,48 (30), KH0168: 0,74 (5), KH0486: — (—) | -5,09 |
| KH0130 + KH0179 + KH0188 | 556 + 419 + 400 = 1375 | S5 (0,025; 1,000) | mismo lote (rango de catálogo) | KH0130: — (—), KH0179: — (—), KH0188: -4,89 (33) | -5,55 |
| KH0151 + KH0157 + KH0179 | 1961 + 440 + 419 = 2820 | S5 (0,025; 1,000) | mismo lote (rango de catálogo) | KH0151: — (—), KH0157: -13,58 (102), KH0179: — (—) | -14,83 |
| KH0177 + KH0458 + KH0460 | 200 + 187 + 562 = 949 | S5 (0,025; 1,000) | mismo lote (rango de catálogo); mismo número de museo | KH0177: — (—), KH0458: — (—), KH0460: -18,42 (134) | -7,49 |
| KH0177 + KH0458 + KH0474 | 200 + 187 + 1269 = 1656 | S5 (0,025; 1,000) | mismo lote (rango de catálogo) | KH0177: — (—), KH0458: — (—), KH0474: -135,95 (238) | -22,94 |
| KH0494 + KH0495 | 1993 + 31 = 2024 | S3 (0,026; 1,000) | mismo número de museo | KH0494: -13,87 (105), KH0495: — (—) | -7,35 |
| KH0124 + KH0479 + KH0480 | 424 + 439 + 401 = 1264 | S5 (0,026; 1,000) | mismo lote (rango de catálogo); mismo número de museo; nota explícita | KH0124: — (—), KH0479: -10,64 (77), KH0480: 0,41 (8) | 0,34 |
| KH0124 + KH0480 + KH0481 | 424 + 401 + 36 = 861 | S5 (0,026; 1,000) | mismo lote (rango de catálogo); mismo número de museo; nota explícita | KH0124: — (—), KH0480: 0,41 (8), KH0481: — (—) | -0,86 |
| KH0129 + KH0157 + KH0179 | 12045 + 440 + 419 = 12904 | S5 (0,026; 1,000) | mismo lote (rango de catálogo) | KH0129: -4,48 (30), KH0157: -13,58 (102), KH0179: — (—) | -6,21 |
| KH0137 + KH0157 + KH0179 | 15647 + 440 + 419 = 16506 | S5 (0,026; 1,000) | mismo lote (rango de catálogo) | KH0137: -61,32 (221), KH0157: -13,58 (102), KH0179: — (—) | -15,41 |
| KH0147 + KH0161 + KH0451 | 6646 + 19077 + 6301 = 32024 | S5 (0,026; 1,000) | mismo lote (rango de catálogo) | KH0147: -23,14 (165), KH0161: -113,10 (235), KH0451: -152,61 (239) | -17,35 |
| KH0157 + KH0179 + KH0486 | 440 + 419 + 59 = 918 | S5 (0,026; 1,000) | mismo lote (rango de catálogo) | KH0157: -13,58 (102), KH0179: — (—), KH0486: — (—) | -10,69 |
| KH0179 + KH0188 + KH0458 | 419 + 400 + 187 = 1006 | S3 (0,042; 1,000), S5 (0,026; 1,000) | mismo lote (rango de catálogo) | KH0179: — (—), KH0188: -4,89 (33), KH0458: — (—) | -5,55 |
| KH0070 + KH0074 + KH0075 | 81 + 484 + 453 = 1018 | S3 (0,032; 1,000), S5 (0,027; 1,000) | misma ficha QU; mismo número de museo; nota explícita | KH0070: — (—), KH0074: — (—), KH0075: — (—) | -32,23 |
| KH0110 + KH0114 + KH0467 | 131 + 700 + 753 = 1584 | S5 (0,027; 1,000) | mismo lote (rango de catálogo) | KH0110: — (—), KH0114: — (—), KH0467: -71,44 (227) | -5,52 |
| KH0115 + KH0147 + KH0451 | 920 + 6646 + 6301 = 13867 | S5 (0,027; 1,000) | mismo lote (rango de catálogo) | KH0115: — (—), KH0147: -23,14 (165), KH0451: -152,61 (239) | -12,92 |
| KH0120 + KH0121 + KH0149 | 10184 + 2287 + 2438 = 14909 | S5 (0,027; 1,000) | mismo lote (rango de catálogo); mismo número de museo | KH0120: -8,64 (63), KH0121: — (—), KH0149: -41,89 (203) | -8,93 |
| KH0124 + KH0180 + KH0480 | 424 + 269 + 401 = 1094 | S5 (0,027; 1,000) | mismo lote (rango de catálogo) | KH0124: — (—), KH0180: — (—), KH0480: 0,41 (8) | 1,54 |
| KH0130 + KH0157 + KH0179 | 556 + 440 + 419 = 1415 | S5 (0,027; 1,000) | mismo lote (rango de catálogo) | KH0130: — (—), KH0157: -13,58 (102), KH0179: — (—) | -7,58 |
| KH0134 + KH0177 + KH0458 | 292175 + 200 + 187 = 292562 | S5 (0,027; 1,000) | mismo lote (rango de catálogo) | KH0134: — (—), KH0177: — (—), KH0458: — (—) | -206,93 |
| KH0141 + KH0179 + KH0188 | 2875 + 419 + 400 = 3694 | S5 (0,027; 1,000) | mismo lote (rango de catálogo) | KH0141: -12,40 (90), KH0179: — (—), KH0188: -4,89 (33) | -6,63 |
| KH0147 + KH0167 + KH0451 | 6646 + 146 + 6301 = 13093 | S5 (0,027; 1,000) | mismo lote (rango de catálogo) | KH0147: -23,14 (165), KH0167: — (—), KH0451: -152,61 (239) | -15,42 |
| KH0151 + KH0166 + KH0457 | 1961 + 2118 + 4260 = 8339 | S5 (0,027; 1,000) | mismo lote (rango de catálogo) | KH0151: — (—), KH0166: — (—), KH0457: — (—) | 2,62 |
| KH0154 + KH0157 + KH0179 | 4354 + 440 + 419 = 5213 | S5 (0,027; 1,000) | mismo lote (rango de catálogo) | KH0154: — (—), KH0157: -13,58 (102), KH0179: — (—) | -15,16 |
| KH0157 + KH0179 + KH0474 | 440 + 419 + 1269 = 2128 | S5 (0,027; 1,000) | mismo lote (rango de catálogo) | KH0157: -13,58 (102), KH0179: — (—), KH0474: -135,95 (238) | -5,01 |
| KH0160 + KH0172 + KH0456 | 8148 + 3846 + 8810 = 20804 | S5 (0,027; 1,000) | mismo lote (rango de catálogo) | KH0160: -24,08 (170), KH0172: -7,11 (51), KH0456: — (—) | -7,19 |
| KH0160 + KH0184 + KH0456 | 8148 + 1275 + 8810 = 18233 | S5 (0,027; 1,000) | mismo lote (rango de catálogo) | KH0160: -24,08 (170), KH0184: — (—), KH0456: — (—) | -23,40 |
| KH0162 + KH0179 + KH0188 | 624 + 419 + 400 = 1443 | S5 (0,027; 1,000) | mismo lote (rango de catálogo) | KH0162: — (—), KH0179: — (—), KH0188: -4,89 (33) | -5,70 |
| KH0177 + KH0188 + KH0458 | 200 + 400 + 187 = 787 | S5 (0,027; 1,000) | mismo lote (rango de catálogo) | KH0177: — (—), KH0188: -4,89 (33), KH0458: — (—) | -5,51 |
| KH0355 + KH0356 | 27 + 29 = 56 | S1 (0,028; 1,000), S2 (0,028; 1,000) | mismo lote (catálogo); mismo número de museo; nota explícita | KH0355: — (—), KH0356: -44,12 (205) | -15,94 |
| KH0124 + KH0478 + KH0480 | 424 + 2219 + 401 = 3044 | S5 (0,028; 1,000) | mismo lote (rango de catálogo); mismo número de museo | KH0124: — (—), KH0478: -5,80 (44), KH0480: 0,41 (8) | -2,23 |
| KH0131 + KH0151 + KH0166 | 4793 + 1961 + 2118 = 8872 | S5 (0,028; 1,000) | mismo lote (rango de catálogo) | KH0131: -37,51 (196), KH0151: — (—), KH0166: — (—) | -16,14 |
| KH0137 + KH0177 + KH0458 | 15647 + 200 + 187 = 16034 | S5 (0,028; 1,000) | mismo lote (rango de catálogo) | KH0137: -61,32 (221), KH0177: — (—), KH0458: — (—) | -38,09 |
| KH0147 + KH0450 + KH0451 | 6646 + 6511 + 6301 = 19458 | S5 (0,028; 1,000) | mismo lote (rango de catálogo); mismo número de museo | KH0147: -23,14 (165), KH0450: -20,63 (153), KH0451: -152,61 (239) | -11,04 |
| KH0157 + KH0179 + KH0196 | 440 + 419 + 23333 = 24192 | S5 (0,028; 1,000) | mismo lote (rango de catálogo) | KH0157: -13,58 (102), KH0179: — (—), KH0196: -44,07 (204) | -15,68 |
| KH0166 + KH0177 + KH0458 | 2118 + 200 + 187 = 2505 | S5 (0,028; 1,000) | mismo lote (rango de catálogo) | KH0166: — (—), KH0177: — (—), KH0458: — (—) | -12,53 |
| KH0177 + KH0196 + KH0458 | 200 + 23333 + 187 = 23720 | S5 (0,028; 1,000) | mismo lote (rango de catálogo) | KH0177: — (—), KH0196: -44,07 (204), KH0458: — (—) | -15,70 |
| KH0110 + KH0161 + KH0467 | 131 + 19077 + 753 = 19961 | S3 (0,029; 1,000) | mismo lote (rango de catálogo) | KH0110: — (—), KH0161: -113,10 (235), KH0467: -71,44 (227) | -31,68 |
| KH0119 + KH0151 + KH0166 | 290 + 1961 + 2118 = 4369 | S5 (0,029; 1,000) | mismo lote (rango de catálogo) | KH0119: — (—), KH0151: — (—), KH0166: — (—) | -13,66 |
| KH0121 + KH0138 + KH0149 | 2287 + 1326 + 2438 = 6051 | S5 (0,029; 1,000) | mismo lote (rango de catálogo) | KH0121: — (—), KH0138: -31,06 (188), KH0149: -41,89 (203) | -6,20 |
| KH0124 + KH0132 + KH0480 | 424 + 5566 + 401 = 6391 | S5 (0,029; 1,000) | mismo lote (rango de catálogo) | KH0124: — (—), KH0132: — (—), KH0480: 0,41 (8) | -0,74 |
| KH0129 + KH0179 + KH0188 | 12045 + 419 + 400 = 12864 | S5 (0,029; 1,000) | mismo lote (rango de catálogo) | KH0129: -4,48 (30), KH0179: — (—), KH0188: -4,89 (33) | -4,96 |
| KH0137 + KH0151 + KH0166 | 15647 + 1961 + 2118 = 19726 | S3 (0,052; 1,000), S5 (0,029; 1,000) | mismo lote (rango de catálogo) | KH0137: -61,32 (221), KH0151: — (—), KH0166: — (—) | -14,51 |
| KH0151 + KH0179 + KH0188 | 1961 + 419 + 400 = 2780 | S5 (0,029; 1,000) | mismo lote (rango de catálogo) | KH0151: — (—), KH0179: — (—), KH0188: -4,89 (33) | -5,70 |
| KH0157 + KH0179 + KH0460 | 440 + 419 + 562 = 1421 | S5 (0,029; 1,000) | mismo lote (rango de catálogo) | KH0157: -13,58 (102), KH0179: — (—), KH0460: -18,42 (134) | -9,95 |
| KH0158 + KH0177 + KH0458 | 127 + 200 + 187 = 514 | S5 (0,029; 1,000) | mismo lote (rango de catálogo) | KH0158: — (—), KH0177: — (—), KH0458: — (—) | — |
| KH0160 + KH0456 + KH0485 | 8148 + 8810 + 47751 = 64709 | S5 (0,029; 1,000) | mismo lote (rango de catálogo) | KH0160: -24,08 (170), KH0456: — (—), KH0485: — (—) | -22,60 |
| KH0179 + KH0188 + KH0460 | 419 + 400 + 562 = 1381 | S5 (0,029; 1,000) | mismo lote (rango de catálogo) | KH0179: — (—), KH0188: -4,89 (33), KH0460: -18,42 (134) | 2,06 |
| KH0180 + KH0467 | 269 + 753 = 1022 | S2 (0,030; 1,000) | mismo lote (rango de catálogo) | KH0180: — (—), KH0467: -71,44 (227) | -9,05 |
| KH0480 + KH0482 | 401 + 1104 = 1505 | S2 (0,030; 1,000) | mismo número de museo; nota explícita | KH0480: 0,41 (8), KH0482: — (—) | -0,77 |
| KH0074 + KH0075 + KH0077 | 484 + 453 + 701 = 1638 | S5 (0,030; 1,000) | misma ficha QU; mismo número de museo; nota explícita | KH0074: — (—), KH0075: — (—), KH0077: — (—) | -19,77 |
| KH0114 + KH0147 + KH0451 | 700 + 6646 + 6301 = 13647 | S5 (0,030; 1,000) | mismo lote (rango de catálogo) | KH0114: — (—), KH0147: -23,14 (165), KH0451: -152,61 (239) | -23,64 |
| KH0124 + KH0184 + KH0480 | 424 + 1275 + 401 = 2100 | S5 (0,030; 1,000) | mismo lote (rango de catálogo) | KH0124: — (—), KH0184: — (—), KH0480: 0,41 (8) | -1,76 |
| KH0133 + KH0160 + KH0456 | 105087 + 8148 + 8810 = 122045 | S5 (0,030; 1,000) | mismo lote (rango de catálogo) | KH0133: — (—), KH0160: -24,08 (170), KH0456: — (—) | -22,41 |
| KH0134 + KH0157 + KH0179 | 292175 + 440 + 419 = 293034 | S5 (0,030; 1,000) | mismo lote (rango de catálogo) | KH0134: — (—), KH0157: -13,58 (102), KH0179: — (—) | -15,01 |
| KH0151 + KH0166 + KH0460 | 1961 + 2118 + 562 = 4641 | S5 (0,030; 1,000) | mismo lote (rango de catálogo) | KH0151: — (—), KH0166: — (—), KH0460: -18,42 (134) | -16,42 |
| KH0157 + KH0179 + KH0458 | 440 + 419 + 187 = 1046 | S5 (0,030; 1,000) | mismo lote (rango de catálogo) | KH0157: -13,58 (102), KH0179: — (—), KH0458: — (—) | -13,64 |
| KH0159 + KH0179 + KH0188 | 362158 + 419 + 400 = 362977 | S5 (0,030; 1,000) | mismo lote (rango de catálogo) | KH0159: -102,29 (234), KH0179: — (—), KH0188: -4,89 (33) | -6,31 |
| KH0166 + KH0179 + KH0188 | 2118 + 419 + 400 = 2937 | S5 (0,030; 1,000) | mismo lote (rango de catálogo) | KH0166: — (—), KH0179: — (—), KH0188: -4,89 (33) | -5,83 |
| KH0119 + KH0157 + KH0179 | 290 + 440 + 419 = 1149 | S5 (0,031; 1,000) | mismo lote (rango de catálogo) | KH0119: — (—), KH0157: -13,58 (102), KH0179: — (—) | -14,59 |
| KH0119 + KH0179 + KH0188 | 290 + 419 + 400 = 1109 | S5 (0,031; 1,000) | mismo lote (rango de catálogo) | KH0119: — (—), KH0179: — (—), KH0188: -4,89 (33) | -5,55 |
| KH0121 + KH0139 + KH0149 | 2287 + 19585 + 2438 = 24310 | S5 (0,031; 1,000) | mismo lote (rango de catálogo) | KH0121: — (—), KH0139: — (—), KH0149: -41,89 (203) | -22,11 |
| KH0124 + KH0438 + KH0480 | 424 + 23167 + 401 = 23992 | S5 (0,031; 1,000) | mismo lote (rango de catálogo) | KH0124: — (—), KH0438: -11,01 (80), KH0480: 0,41 (8) | 0,20 |
| KH0130 + KH0151 + KH0166 | 556 + 1961 + 2118 = 4635 | S5 (0,031; 1,000) | mismo lote (rango de catálogo) | KH0130: — (—), KH0151: — (—), KH0166: — (—) | -14,04 |
| KH0154 + KH0179 + KH0188 | 4354 + 419 + 400 = 5173 | S5 (0,031; 1,000) | mismo lote (rango de catálogo) | KH0154: — (—), KH0179: — (—), KH0188: -4,89 (33) | -5,95 |
| KH0157 + KH0162 + KH0179 | 440 + 624 + 419 = 1483 | S5 (0,031; 1,000) | mismo lote (rango de catálogo) | KH0157: -13,58 (102), KH0162: — (—), KH0179: — (—) | -14,80 |
| KH0157 + KH0179 + KH0188 | 440 + 419 + 400 = 1259 | S5 (0,031; 1,000) | mismo lote (rango de catálogo) | KH0157: -13,58 (102), KH0179: — (—), KH0188: -4,89 (33) | -0,85 |
| KH0177 + KH0457 + KH0458 | 200 + 4260 + 187 = 4647 | S5 (0,031; 1,000) | mismo lote (rango de catálogo) | KH0177: — (—), KH0457: — (—), KH0458: — (—) | -56,89 |
| KH0177 + KH0458 + KH0486 | 200 + 187 + 59 = 446 | S5 (0,031; 1,000) | mismo lote (rango de catálogo) | KH0177: — (—), KH0458: — (—), KH0486: — (—) | -36,30 |
| KH0199 + KH0202 + KH0204 | 36 + 139 + 146 = 321 | S5 (0,031; 1,000) | nota explícita | KH0199: — (—), KH0202: -18,09 (132), KH0204: -31,97 (189) | -8,52 |
| KH0071 + KH0074 + KH0075 | 53 + 484 + 453 = 990 | S3 (0,050; 1,000), S5 (0,032; 1,000) | misma ficha QU; mismo número de museo; nota explícita | KH0071: — (—), KH0074: — (—), KH0075: — (—) | -35,09 |
| KH0119 + KH0177 + KH0458 | 290 + 200 + 187 = 677 | S5 (0,032; 1,000) | mismo lote (rango de catálogo) | KH0119: — (—), KH0177: — (—), KH0458: — (—) | — |
| KH0134 + KH0179 + KH0188 | 292175 + 419 + 400 = 292994 | S5 (0,032; 1,000) | mismo lote (rango de catálogo) | KH0134: — (—), KH0179: — (—), KH0188: -4,89 (33) | -5,83 |
| KH0141 + KH0157 + KH0179 | 2875 + 440 + 419 = 3734 | S5 (0,032; 1,000) | mismo lote (rango de catálogo) | KH0141: -12,40 (90), KH0157: -13,58 (102), KH0179: — (—) | -8,86 |
| KH0147 + KH0172 + KH0451 | 6646 + 3846 + 6301 = 16793 | S5 (0,032; 1,000) | mismo lote (rango de catálogo) | KH0147: -23,14 (165), KH0172: -7,11 (51), KH0451: -152,61 (239) | -7,49 |
| KH0151 + KH0154 + KH0166 | 1961 + 4354 + 2118 = 8433 | S5 (0,032; 1,000) | mismo lote (rango de catálogo) | KH0151: — (—), KH0154: — (—), KH0166: — (—) | -7,42 |
| KH0157 + KH0177 + KH0179 | 440 + 200 + 419 = 1059 | S5 (0,032; 1,000) | mismo lote (rango de catálogo); mismo número de museo | KH0157: -13,58 (102), KH0177: — (—), KH0179: — (—) | -14,34 |
| KH0157 + KH0177 + KH0458 | 440 + 200 + 187 = 827 | S5 (0,032; 1,000) | mismo lote (rango de catálogo) | KH0157: -13,58 (102), KH0177: — (—), KH0458: — (—) | -9,28 |
| KH0160 + KH0184 + KH0467 | 8148 + 1275 + 753 = 10176 | S3 (0,032; 1,000) | mismo lote (rango de catálogo) | KH0160: -24,08 (170), KH0184: — (—), KH0467: -71,44 (227) | -13,88 |
| KH0177 + KH0179 + KH0458 | 200 + 419 + 187 = 806 | S5 (0,032; 1,000) | mismo lote (rango de catálogo); mismo número de museo | KH0177: — (—), KH0179: — (—), KH0458: — (—) | — |
| KH0479 + KH0480 | 439 + 401 = 840 | S2 (0,033; 1,000) | mismo número de museo; nota explícita | KH0479: -10,64 (77), KH0480: 0,41 (8) | 0,41 |
| KH0116 + KH0124 + KH0480 | 641 + 424 + 401 = 1466 | S5 (0,033; 1,000) | mismo lote (rango de catálogo) | KH0116: — (—), KH0124: — (—), KH0480: 0,41 (8) | -0,58 |
| KH0117 + KH0119 + KH0131 | 15196 + 290 + 4793 = 20279 | S3 (0,033; 1,000) | mismo lote (rango de catálogo) | KH0117: — (—), KH0119: — (—), KH0131: -37,51 (196) | -19,88 |
| KH0129 + KH0177 + KH0458 | 12045 + 200 + 187 = 12432 | S5 (0,033; 1,000) | mismo lote (rango de catálogo) | KH0129: -4,48 (30), KH0177: — (—), KH0458: — (—) | -4,72 |
| KH0131 + KH0179 + KH0188 | 4793 + 419 + 400 = 5612 | S5 (0,033; 1,000) | mismo lote (rango de catálogo) | KH0131: -37,51 (196), KH0179: — (—), KH0188: -4,89 (33) | -6,15 |
| KH0151 + KH0157 + KH0166 | 1961 + 440 + 2118 = 4519 | S5 (0,033; 1,000) | mismo lote (rango de catálogo) | KH0151: — (—), KH0157: -13,58 (102), KH0166: — (—) | -15,29 |
| KH0151 + KH0159 + KH0166 | 1961 + 362158 + 2118 = 366237 | S5 (0,033; 1,000) | mismo lote (rango de catálogo) | KH0151: — (—), KH0159: -102,29 (234), KH0166: — (—) | -21,96 |
| KH0177 + KH0179 + KH0188 | 200 + 419 + 400 = 1019 | S3 (0,039; 1,000), S5 (0,033; 1,000) | mismo lote (rango de catálogo); mismo número de museo | KH0177: — (—), KH0179: — (—), KH0188: -4,89 (33) | -5,37 |
| KH0110 + KH0160 + KH0456 | 131 + 8148 + 8810 = 17089 | S5 (0,034; 1,000) | mismo lote (rango de catálogo) | KH0110: — (—), KH0160: -24,08 (170), KH0456: — (—) | -3,06 |
| KH0114 + KH0161 + KH0167 | 700 + 19077 + 146 = 19923 | S3 (0,034; 1,000) | mismo lote (rango de catálogo) | KH0114: — (—), KH0161: -113,10 (235), KH0167: — (—) | -52,82 |
| KH0119 + KH0179 + KH0474 | 290 + 419 + 1269 = 1978 | S3 (0,034; 1,000) | mismo lote (rango de catálogo) | KH0119: — (—), KH0179: — (—), KH0474: -135,95 (238) | -30,71 |
| KH0131 + KH0177 + KH0458 | 4793 + 200 + 187 = 5180 | S5 (0,034; 1,000) | mismo lote (rango de catálogo) | KH0131: -37,51 (196), KH0177: — (—), KH0458: — (—) | -39,86 |
| KH0157 + KH0178 + KH0179 | 440 + 73 + 419 = 932 | S5 (0,034; 1,000) | misma ficha QU; mismo lote (rango de catálogo); mismo número de museo | KH0157: -13,58 (102), KH0178: — (—), KH0179: — (—) | -4,50 |
| KH0179 + KH0188 + KH0457 | 419 + 400 + 4260 = 5079 | S5 (0,034; 1,000) | mismo lote (rango de catálogo) | KH0179: — (—), KH0188: -4,89 (33), KH0457: — (—) | -5,83 |
| KH0131 + KH0154 | 4793 + 4354 = 9147 | S2 (0,035; 1,000) | mismo lote (rango de catálogo) | KH0131: -37,51 (196), KH0154: — (—) | -40,63 |
| KH0115 + KH0161 + KH0167 | 920 + 19077 + 146 = 20143 | S3 (0,035; 1,000) | mismo lote (rango de catálogo) | KH0115: — (—), KH0161: -113,10 (235), KH0167: — (—) | -46,64 |
| KH0119 + KH0166 + KH0461 | 290 + 2118 + 1667 = 4075 | S3 (0,035; 1,000) | mismo lote (rango de catálogo) | KH0119: — (—), KH0166: — (—), KH0461: -19,72 (144) | -9,36 |
| KH0123 + KH0129 + KH0179 | 27754 + 12045 + 419 = 40218 | S3 (0,035; 1,000) | mismo lote (rango de catálogo) | KH0123: -13,99 (108), KH0129: -4,48 (30), KH0179: — (—) | -6,78 |
| KH0124 + KH0125 + KH0480 | 424 + 975 + 401 = 1800 | S5 (0,035; 1,000) | mismo lote (rango de catálogo); mismo número de museo; nota explícita | KH0124: — (—), KH0125: — (—), KH0480: 0,41 (8) | 2,56 |
| KH0129 + KH0131 + KH0141 | 12045 + 4793 + 2875 = 19713 | S3 (0,035; 1,000) | mismo lote (rango de catálogo) | KH0129: -4,48 (30), KH0131: -37,51 (196), KH0141: -12,40 (90) | -6,60 |
| KH0141 + KH0177 + KH0458 | 2875 + 200 + 187 = 3262 | S5 (0,035; 1,000) | mismo lote (rango de catálogo) | KH0141: -12,40 (90), KH0177: — (—), KH0458: — (—) | -9,02 |
| KH0147 + KH0192 + KH0451 | 6646 + 9685 + 6301 = 22632 | S5 (0,035; 1,000) | mismo lote (rango de catálogo) | KH0147: -23,14 (165), KH0192: -13,74 (103), KH0451: -152,61 (239) | -12,95 |
| KH0151 + KH0166 + KH0188 | 1961 + 2118 + 400 = 4479 | S5 (0,035; 1,000) | mismo lote (rango de catálogo) | KH0151: — (—), KH0166: — (—), KH0188: -4,89 (33) | -6,05 |
| KH0151 + KH0166 + KH0474 | 1961 + 2118 + 1269 = 5348 | S5 (0,035; 1,000) | mismo lote (rango de catálogo) | KH0151: — (—), KH0166: — (—), KH0474: -135,95 (238) | -6,35 |
| KH0158 + KH0179 + KH0188 | 127 + 419 + 400 = 946 | S5 (0,035; 1,000) | mismo lote (rango de catálogo) | KH0158: — (—), KH0179: — (—), KH0188: -4,89 (33) | -5,53 |
| KH0438 + KH0481 + KH0483 | 23167 + 36 + 76343 = 99546 | S3 (0,035; 1,000) | mismo lote (rango de catálogo) | KH0438: -11,01 (80), KH0481: — (—), KH0483: — (—) | -12,77 |
| KH0090 + KH0091 | 108 + 101 = 209 | S1 (0,036; 1,000), S2 (0,036; 1,000) | mismo lote (catálogo); nota explícita | KH0090: -16,51 (119), KH0091: -26,65 (177) | -14,80 |
| KH0118 + KH0147 + KH0451 | 205515 + 6646 + 6301 = 218462 | S5 (0,036; 1,000) | mismo lote (rango de catálogo) | KH0118: — (—), KH0147: -23,14 (165), KH0451: -152,61 (239) | -23,24 |
| KH0123 + KH0129 + KH0188 | 27754 + 12045 + 400 = 40199 | S3 (0,036; 1,000) | mismo lote (rango de catálogo) | KH0123: -13,99 (108), KH0129: -4,48 (30), KH0188: -4,89 (33) | -6,93 |
| KH0151 + KH0166 + KH0196 | 1961 + 2118 + 23333 = 27412 | S5 (0,036; 1,000) | mismo lote (rango de catálogo) | KH0151: — (—), KH0166: — (—), KH0196: -44,07 (204) | -16,40 |
| KH0285 + KH0286 | 1415 + 4181 = 5596 | S2 (0,037; 1,000) | mismo número de museo | KH0285: — (—), KH0286: — (—) | — |
| KH0179 + KH0188 + KH0486 | 419 + 400 + 59 = 878 | S5 (0,037; 1,000) | mismo lote (rango de catálogo) | KH0179: — (—), KH0188: -4,89 (33), KH0486: — (—) | 3,57 |
| KH0184 + KH0478 + KH0479 | 1275 + 2219 + 439 = 3933 | S3 (0,037; 1,000) | mismo lote (rango de catálogo); mismo número de museo | KH0184: — (—), KH0478: -5,80 (44), KH0479: -10,64 (77) | -3,76 |
| KH0161 + KH0451 | 19077 + 6301 = 25378 | S2 (0,038; 1,000) | mismo lote (rango de catálogo) | KH0161: -113,10 (235), KH0451: -152,61 (239) | -22,69 |
| KH0177 + KH0460 | 200 + 562 = 762 | S2 (0,038; 1,000) | mismo lote (rango de catálogo) | KH0177: — (—), KH0460: -18,42 (134) | -18,26 |
| KH0458 + KH0460 | 187 + 562 = 749 | S2 (0,038; 1,000) | mismo número de museo | KH0458: — (—), KH0460: -18,42 (134) | -7,21 |
| KH0073 + KH0074 + KH0075 | 134 + 484 + 453 = 1071 | S5 (0,038; 1,000) | misma ficha QU; mismo número de museo; nota explícita | KH0073: -17,67 (129), KH0074: — (—), KH0075: — (—) | -20,68 |
| KH0113 + KH0151 + KH0474 | 787 + 1961 + 1269 = 4017 | S3 (0,038; 1,000) | mismo lote (rango de catálogo) | KH0113: -9,95 (72), KH0151: — (—), KH0474: -135,95 (238) | -10,78 |
| KH0116 + KH0125 + KH0480 | 641 + 975 + 401 = 2017 | S3 (0,038; 1,000) | mismo lote (rango de catálogo) | KH0116: — (—), KH0125: — (—), KH0480: 0,41 (8) | 2,07 |
| KH0117 + KH0162 + KH0457 | 15196 + 624 + 4260 = 20080 | S3 (0,038; 1,000) | mismo lote (rango de catálogo) | KH0117: — (—), KH0162: — (—), KH0457: — (—) | -1,24 |
| KH0137 + KH0177 + KH0457 | 15647 + 200 + 4260 = 20107 | S3 (0,038; 1,000) | mismo lote (rango de catálogo) | KH0137: -61,32 (221), KH0177: — (—), KH0457: — (—) | -22,06 |
| KH0151 + KH0177 + KH0458 | 1961 + 200 + 187 = 2348 | S5 (0,038; 1,000) | mismo lote (rango de catálogo) | KH0151: — (—), KH0177: — (—), KH0458: — (—) | -21,51 |
| KH0158 + KH0181 + KH0460 | 127 + 325 + 562 = 1014 | S3 (0,038; 1,000) | mismo lote (rango de catálogo) | KH0158: — (—), KH0181: — (—), KH0460: -18,42 (134) | -4,69 |
| KH0160 + KH0184 + KH0480 | 8148 + 1275 + 401 = 9824 | S3 (0,038; 1,000) | mismo lote (rango de catálogo) | KH0160: -24,08 (170), KH0184: — (—), KH0480: 0,41 (8) | -2,85 |
| KH0162 + KH0177 + KH0458 | 624 + 200 + 187 = 1011 | S3 (0,047; 1,000), S5 (0,038; 1,000) | mismo lote (rango de catálogo) | KH0162: — (—), KH0177: — (—), KH0458: — (—) | -40,78 |
| KH0284 + KH0287 | 1000 + 1032 = 2032 | S3 (0,039; 1,000) | mismo número de museo; nota explícita | KH0284: — (—), KH0287: — (—) | — |
| KH0119 + KH0178 + KH0461 | 290 + 73 + 1667 = 2030 | S3 (0,039; 1,000) | mismo lote (rango de catálogo) | KH0119: — (—), KH0178: — (—), KH0461: -19,72 (144) | -12,67 |
| KH0124 + KH0479 + KH0482 | 424 + 439 + 1104 = 1967 | S3 (0,039; 1,000) | mismo lote (rango de catálogo); mismo número de museo | KH0124: — (—), KH0479: -10,64 (77), KH0482: — (—) | -11,55 |
| KH0131 + KH0157 + KH0179 | 4793 + 440 + 419 = 5652 | S5 (0,039; 1,000) | mismo lote (rango de catálogo) | KH0131: -37,51 (196), KH0157: -13,58 (102), KH0179: — (—) | -15,28 |
| KH0151 + KH0166 + KH0179 | 1961 + 2118 + 419 = 4498 | S5 (0,039; 1,000) | mismo lote (rango de catálogo) | KH0151: — (—), KH0166: — (—), KH0179: — (—) | -11,26 |
| KH0130 + KH0458 | 556 + 187 = 743 | S2 (0,040; 1,000) | mismo lote (rango de catálogo) | KH0130: — (—), KH0458: — (—) | — |
| KH0157 + KH0188 | 440 + 400 = 840 | S2 (0,040; 1,000) | mismo lote (rango de catálogo) | KH0157: -13,58 (102), KH0188: -4,89 (33) | 0,51 |
| KH0117 + KH0141 + KH0151 | 15196 + 2875 + 1961 = 20032 | S3 (0,040; 1,000) | mismo lote (rango de catálogo) | KH0117: — (—), KH0141: -12,40 (90), KH0151: — (—) | -13,62 |
| KH0119 + KH0461 + KH0486 | 290 + 1667 + 59 = 2016 | S3 (0,040; 1,000) | mismo lote (rango de catálogo) | KH0119: — (—), KH0461: -19,72 (144), KH0486: — (—) | -11,19 |
| KH0123 + KH0129 + KH0458 | 27754 + 12045 + 187 = 39986 | S3 (0,040; 1,000) | mismo lote (rango de catálogo) | KH0123: -13,99 (108), KH0129: -4,48 (30), KH0458: — (—) | -2,66 |
| KH0124 + KH0438 + KH0483 | 424 + 23167 + 76343 = 99934 | S3 (0,040; 1,000) | mismo lote (rango de catálogo) | KH0124: — (—), KH0438: -11,01 (80), KH0483: — (—) | -13,07 |
| KH0132 + KH0155 + KH0480 | 5566 + 3977 + 401 = 9944 | S3 (0,040; 1,000) | mismo lote (rango de catálogo) | KH0132: — (—), KH0155: — (—), KH0480: 0,41 (8) | -1,09 |
| KH0179 + KH0181 + KH0474 | 419 + 325 + 1269 = 2013 | S3 (0,040; 1,000) | mismo lote (rango de catálogo) | KH0179: — (—), KH0181: — (—), KH0474: -135,95 (238) | 0,15 |
| KH0180 + KH0184 + KH0479 | 269 + 1275 + 439 = 1983 | S3 (0,040; 1,000) | mismo lote (rango de catálogo) | KH0180: — (—), KH0184: — (—), KH0479: -10,64 (77) | -14,10 |
| KH0124 + KH0184 | 424 + 1275 = 1699 | S2 (0,041; 1,000) | mismo lote (rango de catálogo) | KH0124: — (—), KH0184: — (—) | — |
| KH0130 + KH0177 | 556 + 200 = 756 | S2 (0,041; 1,000) | mismo lote (rango de catálogo) | KH0130: — (—), KH0177: — (—) | — |
| KH0177 + KH0178 | 200 + 73 = 273 | S2 (0,041; 1,000) | mismo número de museo | KH0177: — (—), KH0178: — (—) | — |
| KH0179 + KH0474 | 419 + 1269 = 1688 | S2 (0,041; 1,000) | mismo lote (rango de catálogo) | KH0179: — (—), KH0474: -135,95 (238) | -49,95 |
| KH0074 + KH0075 + KH0079 | 484 + 453 + 2237 = 3174 | S5 (0,041; 1,000) | misma ficha QU; mismo número de museo; nota explícita | KH0074: — (—), KH0075: — (—), KH0079: -3,22 (24) | -3,41 |
| KH0119 + KH0162 + KH0178 | 290 + 624 + 73 = 987 | S3 (0,041; 1,000) | mismo lote (rango de catálogo) | KH0119: — (—), KH0162: — (—), KH0178: — (—) | -31,87 |
| KH0123 + KH0159 + KH0457 | 27754 + 362158 + 4260 = 394172 | S3 (0,041; 1,000) | mismo lote (rango de catálogo) | KH0123: -13,99 (108), KH0159: -102,29 (234), KH0457: — (—) | -15,12 |
| KH0290 + KH0292 | 226 + 179 = 405 | S3 (0,042; 1,000) | mismo número de museo | KH0290: — (—), KH0292: — (—) | -10,08 |
| KH0441 + KH0443 | 1836 + 166 = 2002 | S3 (0,042; 1,000) | mismo número de museo | KH0441: -25,16 (176), KH0443: -6,18 (46) | -8,80 |
| KH0110 + KH0115 + KH0456 | 131 + 920 + 8810 = 9861 | S3 (0,042; 1,000) | mismo lote (rango de catálogo) | KH0110: — (—), KH0115: — (—), KH0456: — (—) | -20,08 |
| KH0113 + KH0123 + KH0129 | 787 + 27754 + 12045 = 40586 | S3 (0,042; 1,000) | mismo lote (rango de catálogo) | KH0113: -9,95 (72), KH0123: -13,99 (108), KH0129: -4,48 (30) | -6,78 |
| KH0117 + KH0188 + KH0457 | 15196 + 400 + 4260 = 19856 | S3 (0,042; 1,000) | mismo lote (rango de catálogo) | KH0117: — (—), KH0188: -4,89 (33), KH0457: — (—) | -6,23 |
| KH0123 + KH0129 + KH0181 | 27754 + 12045 + 325 = 40124 | S3 (0,042; 1,000) | mismo lote (rango de catálogo) | KH0123: -13,99 (108), KH0129: -4,48 (30), KH0181: — (—) | -6,72 |
| KH0130 + KH0141 + KH0460 | 556 + 2875 + 562 = 3993 | S3 (0,042; 1,000) | mismo lote (rango de catálogo) | KH0130: — (—), KH0141: -12,40 (90), KH0460: -18,42 (134) | -7,88 |
| KH0130 + KH0188 + KH0486 | 556 + 400 + 59 = 1015 | S3 (0,042; 1,000) | mismo lote (rango de catálogo) | KH0130: — (—), KH0188: -4,89 (33), KH0486: — (—) | 3,48 |
| KH0137 + KH0188 + KH0196 | 15647 + 400 + 23333 = 39380 | S3 (0,042; 1,000) | mismo lote (rango de catálogo) | KH0137: -61,32 (221), KH0188: -4,89 (33), KH0196: -44,07 (204) | -6,63 |
| KH0177 + KH0460 + KH0474 | 200 + 562 + 1269 = 2031 | S3 (0,042; 1,000) | mismo lote (rango de catálogo) | KH0177: — (—), KH0460: -18,42 (134), KH0474: -135,95 (238) | -16,52 |
| KH0181 + KH0188 + KH0474 | 325 + 400 + 1269 = 1994 | S3 (0,042; 1,000) | mismo lote (rango de catálogo) | KH0181: — (—), KH0188: -4,89 (33), KH0474: -135,95 (238) | -2,26 |
| KH0167 + KH0192 | 146 + 9685 = 9831 | S3 (0,043; 1,000) | mismo lote (rango de catálogo) | KH0167: — (—), KH0192: -13,74 (103) | 1,34 |
| KH0113 + KH0141 + KH0181 | 787 + 2875 + 325 = 3987 | S3 (0,043; 1,000) | mismo lote (rango de catálogo) | KH0113: -9,95 (72), KH0141: -12,40 (90), KH0181: — (—) | -7,71 |
| KH0116 + KH0438 + KH0483 | 641 + 23167 + 76343 = 100151 | S3 (0,043; 1,000) | mismo lote (rango de catálogo) | KH0116: — (—), KH0438: -11,01 (80), KH0483: — (—) | -10,00 |
| KH0116 + KH0478 + KH0482 | 641 + 2219 + 1104 = 3964 | S3 (0,043; 1,000) | mismo lote (rango de catálogo); mismo número de museo | KH0116: — (—), KH0478: -5,80 (44), KH0482: — (—) | -7,58 |
| KH0117 + KH0179 + KH0457 | 15196 + 419 + 4260 = 19875 | S3 (0,043; 1,000) | mismo lote (rango de catálogo) | KH0117: — (—), KH0179: — (—), KH0457: — (—) | -4,08 |
| KH0119 + KH0181 + KH0188 | 290 + 325 + 400 = 1015 | S3 (0,043; 1,000) | mismo lote (rango de catálogo) | KH0119: — (—), KH0181: — (—), KH0188: -4,89 (33) | -2,54 |
| KH0157 + KH0181 + KH0474 | 440 + 325 + 1269 = 2034 | S3 (0,043; 1,000) | mismo lote (rango de catálogo) | KH0157: -13,58 (102), KH0181: — (—), KH0474: -135,95 (238) | -5,75 |
| KH0437 + KH0438 + KH0483 | 1627 + 23167 + 76343 = 101137 | S3 (0,043; 1,000) | mismo lote (rango de catálogo); mismo número de museo | KH0437: -18,44 (135), KH0438: -11,01 (80), KH0483: — (—) | -15,60 |
| KH0438 + KH0480 + KH0483 | 23167 + 401 + 76343 = 99911 | S3 (0,043; 1,000) | mismo lote (rango de catálogo) | KH0438: -11,01 (80), KH0480: 0,41 (8), KH0483: — (—) | -0,66 |
| KH0112 + KH0114 + KH0172 | 15505 + 700 + 3846 = 20051 | S3 (0,044; 1,000) | mismo lote (rango de catálogo) | KH0112: -20,16 (148), KH0114: — (—), KH0172: -7,11 (51) | -7,80 |
| KH0113 + KH0141 + KH0188 | 787 + 2875 + 400 = 4062 | S3 (0,044; 1,000) | mismo lote (rango de catálogo) | KH0113: -9,95 (72), KH0141: -12,40 (90), KH0188: -4,89 (33) | -6,06 |
| KH0117 + KH0119 + KH0154 | 15196 + 290 + 4354 = 19840 | S3 (0,044; 1,000) | mismo lote (rango de catálogo) | KH0117: — (—), KH0119: — (—), KH0154: — (—) | -8,80 |
| KH0119 + KH0123 + KH0129 | 290 + 27754 + 12045 = 40089 | S3 (0,044; 1,000) | mismo lote (rango de catálogo) | KH0119: — (—), KH0123: -13,99 (108), KH0129: -4,48 (30) | -6,69 |
| KH0123 + KH0129 + KH0177 | 27754 + 12045 + 200 = 39999 | S3 (0,044; 1,000) | mismo lote (rango de catálogo) | KH0123: -13,99 (108), KH0129: -4,48 (30), KH0177: — (—) | -6,34 |
| KH0130 + KH0158 + KH0181 | 556 + 127 + 325 = 1008 | S3 (0,044; 1,000) | mismo lote (rango de catálogo) | KH0130: — (—), KH0158: — (—), KH0181: — (—) | -11,28 |
| KH0137 + KH0179 + KH0196 | 15647 + 419 + 23333 = 39399 | S3 (0,044; 1,000) | mismo lote (rango de catálogo) | KH0137: -61,32 (221), KH0179: — (—), KH0196: -44,07 (204) | -14,88 |
| KH0160 + KH0180 + KH0437 | 8148 + 269 + 1627 = 10044 | S3 (0,044; 1,000) | mismo lote (rango de catálogo) | KH0160: -24,08 (170), KH0180: — (—), KH0437: -18,44 (135) | -6,16 |
| KH0184 + KH0437 + KH0482 | 1275 + 1627 + 1104 = 4006 | S3 (0,044; 1,000) | mismo lote (rango de catálogo) | KH0184: — (—), KH0437: -18,44 (135), KH0482: — (—) | -8,74 |
| KH0438 + KH0482 + KH0483 | 23167 + 1104 + 76343 = 100614 | S3 (0,044; 1,000) | mismo lote (rango de catálogo) | KH0438: -11,01 (80), KH0482: — (—), KH0483: — (—) | -14,17 |
| KH0179 + KH0460 | 419 + 562 = 981 | S3 (0,045; 1,000) | mismo lote (rango de catálogo) | KH0179: — (—), KH0460: -18,42 (134) | -17,53 |
| KH0184 + KH0456 | 1275 + 8810 = 10085 | S3 (0,045; 1,000) | mismo lote (rango de catálogo) | KH0184: — (—), KH0456: — (—) | -51,05 |
| KH0116 + KH0132 + KH0155 | 641 + 5566 + 3977 = 10184 | S3 (0,045; 1,000) | mismo lote (rango de catálogo) | KH0116: — (—), KH0132: — (—), KH0155: — (—) | -87,48 |
| KH0123 + KH0129 + KH0460 | 27754 + 12045 + 562 = 40361 | S3 (0,045; 1,000) | mismo lote (rango de catálogo) | KH0123: -13,99 (108), KH0129: -4,48 (30), KH0460: -18,42 (134) | -4,87 |
| KH0172 + KH0192 + KH0451 | 3846 + 9685 + 6301 = 19832 | S3 (0,045; 1,000) | mismo lote (rango de catálogo) | KH0172: -7,11 (51), KH0192: -13,74 (103), KH0451: -152,61 (239) | -8,33 |
| KH0038 + KH0040 | 212 + 188 = 400 | S3 (0,046; 1,000) | mismo número de museo; nota explícita | KH0038: -17,74 (130), KH0040: — (—) | -17,02 |
| KH0110 + KH0172 | 131 + 3846 = 3977 | S3 (0,046; 1,000) | mismo lote (rango de catálogo) | KH0110: — (—), KH0172: -7,11 (51) | -7,35 |
| KH0036 + KH0038 + KH0039 | 107 + 212 + 83 = 402 | S3 (0,046; 1,000) | mismo número de museo; nota explícita | KH0036: -5,01 (36), KH0038: -17,74 (130), KH0039: — (—) | -8,47 |
| KH0113 + KH0117 + KH0457 | 787 + 15196 + 4260 = 20243 | S3 (0,046; 1,000) | mismo lote (rango de catálogo) | KH0113: -9,95 (72), KH0117: — (—), KH0457: — (—) | -9,09 |
| KH0119 + KH0137 + KH0457 | 290 + 15647 + 4260 = 20197 | S3 (0,046; 1,000) | mismo lote (rango de catálogo) | KH0119: — (—), KH0137: -61,32 (221), KH0457: — (—) | -12,01 |
| KH0137 + KH0141 + KH0474 | 15647 + 2875 + 1269 = 19791 | S3 (0,046; 1,000) | mismo lote (rango de catálogo) | KH0137: -61,32 (221), KH0141: -12,40 (90), KH0474: -135,95 (238) | -9,25 |
| KH0179 + KH0188 + KH0196 | 419 + 400 + 23333 = 24152 | S5 (0,046; 1,000) | mismo lote (rango de catálogo) | KH0179: — (—), KH0188: -4,89 (33), KH0196: -44,07 (204) | -6,37 |
| KH0184 + KH0438 + KH0483 | 1275 + 23167 + 76343 = 100785 | S3 (0,046; 1,000) | mismo lote (rango de catálogo) | KH0184: — (—), KH0438: -11,01 (80), KH0483: — (—) | -13,33 |
| KH0438 + KH0467 + KH0483 | 23167 + 753 + 76343 = 100263 | S3 (0,046; 1,000) | mismo lote (rango de catálogo) | KH0438: -11,01 (80), KH0467: -71,44 (227), KH0483: — (—) | -14,32 |
| KH0115 + KH0161 | 920 + 19077 = 19997 | S3 (0,047; 1,000) | mismo lote (rango de catálogo) | KH0115: — (—), KH0161: -113,10 (235) | -55,77 |
| KH0145 + KH0171 | 71 + 30 = 101 | S3 (0,047; 1,000) | nota explícita | KH0145: — (—), KH0171: — (—) | — |
| KH0157 + KH0460 | 440 + 562 = 1002 | S3 (0,047; 1,000) | mismo lote (rango de catálogo) | KH0157: -13,58 (102), KH0460: -18,42 (134) | -0,47 |
| KH0112 + KH0115 + KH0172 | 15505 + 920 + 3846 = 20271 | S3 (0,047; 1,000) | mismo lote (rango de catálogo) | KH0112: -20,16 (148), KH0115: — (—), KH0172: -7,11 (51) | -3,66 |
| KH0123 + KH0137 + KH0159 | 27754 + 15647 + 362158 = 405559 | S3 (0,047; 1,000) | mismo lote (rango de catálogo) | KH0123: -13,99 (108), KH0137: -61,32 (221), KH0159: -102,29 (234) | -14,57 |
| KH0124 + KH0132 + KH0155 | 424 + 5566 + 3977 = 9967 | S3 (0,047; 1,000) | mismo lote (rango de catálogo) | KH0124: — (—), KH0132: — (—), KH0155: — (—) | -65,89 |
| KH0130 + KH0458 + KH0474 | 556 + 187 + 1269 = 2012 | S3 (0,047; 1,000) | mismo lote (rango de catálogo) | KH0130: — (—), KH0458: — (—), KH0474: -135,95 (238) | -33,90 |
| KH0132 + KH0155 + KH0479 | 5566 + 3977 + 439 = 9982 | S3 (0,047; 1,000) | mismo lote (rango de catálogo) | KH0132: — (—), KH0155: — (—), KH0479: -10,64 (77) | -16,76 |
| KH0147 + KH0172 + KH0192 | 6646 + 3846 + 9685 = 20177 | S3 (0,047; 1,000) | mismo lote (rango de catálogo) | KH0147: -23,14 (165), KH0172: -7,11 (51), KH0192: -13,74 (103) | -8,38 |
| KH0184 + KH0456 + KH0481 | 1275 + 8810 + 36 = 10121 | S3 (0,047; 1,000) | mismo lote (rango de catálogo) | KH0184: — (—), KH0456: — (—), KH0481: — (—) | -52,83 |
| KH0117 + KH0123 + KH0159 | 15196 + 27754 + 362158 = 405108 | S3 (0,048; 1,000) | mismo lote (rango de catálogo) | KH0117: — (—), KH0123: -13,99 (108), KH0159: -102,29 (234) | -15,23 |
| KH0117 + KH0141 + KH0461 | 15196 + 2875 + 1667 = 19738 | S3 (0,048; 1,000) | mismo lote (rango de catálogo) | KH0117: — (—), KH0141: -12,40 (90), KH0461: -19,72 (144) | -14,00 |
| KH0119 + KH0137 + KH0154 | 290 + 15647 + 4354 = 20291 | S3 (0,048; 1,000) | mismo lote (rango de catálogo) | KH0119: — (—), KH0137: -61,32 (221), KH0154: — (—) | -16,42 |
| KH0124 + KH0180 + KH0184 | 424 + 269 + 1275 = 1968 | S3 (0,048; 1,000) | mismo lote (rango de catálogo) | KH0124: — (—), KH0180: — (—), KH0184: — (—) | -54,82 |
| KH0137 + KH0154 + KH0177 | 15647 + 4354 + 200 = 20201 | S3 (0,048; 1,000) | mismo lote (rango de catálogo) | KH0137: -61,32 (221), KH0154: — (—), KH0177: — (—) | -20,73 |
| KH0166 + KH0460 + KH0474 | 2118 + 562 + 1269 = 3949 | S3 (0,048; 1,000) | mismo lote (rango de catálogo) | KH0166: — (—), KH0460: -18,42 (134), KH0474: -135,95 (238) | -10,63 |
| KH0180 + KH0456 + KH0467 | 269 + 8810 + 753 = 9832 | S3 (0,048; 1,000) | mismo lote (rango de catálogo) | KH0180: — (—), KH0456: — (—), KH0467: -71,44 (227) | -10,27 |
| KH0130 + KH0157 | 556 + 440 = 996 | S3 (0,049; 1,000) | mismo lote (rango de catálogo) | KH0130: — (—), KH0157: -13,58 (102) | -7,95 |
| KH0155 + KH0481 | 3977 + 36 = 4013 | S3 (0,049; 1,000) | mismo lote (rango de catálogo) | KH0155: — (—), KH0481: — (—) | — |
| KH0437 + KH0480 | 1627 + 401 = 2028 | S3 (0,049; 1,000) | mismo lote (rango de catálogo) | KH0437: -18,44 (135), KH0480: 0,41 (8) | -0,52 |
| KH0110 + KH0115 + KH0161 | 131 + 920 + 19077 = 20128 | S3 (0,049; 1,000) | mismo lote (rango de catálogo) | KH0110: — (—), KH0115: — (—), KH0161: -113,10 (235) | -3,66 |
| KH0117 + KH0177 + KH0457 | 15196 + 200 + 4260 = 19656 | S3 (0,049; 1,000) | mismo lote (rango de catálogo) | KH0117: — (—), KH0177: — (—), KH0457: — (—) | -3,37 |
| KH0123 + KH0129 + KH0159 | 27754 + 12045 + 362158 = 401957 | S3 (0,049; 1,000) | mismo lote (rango de catálogo) | KH0123: -13,99 (108), KH0129: -4,48 (30), KH0159: -102,29 (234) | -6,71 |
| KH0123 + KH0129 + KH0162 | 27754 + 12045 + 624 = 40423 | S3 (0,049; 1,000) | mismo lote (rango de catálogo) | KH0123: -13,99 (108), KH0129: -4,48 (30), KH0162: — (—) | -4,55 |
| KH0137 + KH0141 + KH0461 | 15647 + 2875 + 1667 = 20189 | S3 (0,049; 1,000) | mismo lote (rango de catálogo) | KH0137: -61,32 (221), KH0141: -12,40 (90), KH0461: -19,72 (144) | -10,38 |
| KH0137 + KH0154 + KH0178 | 15647 + 4354 + 73 = 20074 | S3 (0,049; 1,000) | mismo lote (rango de catálogo) | KH0137: -61,32 (221), KH0154: — (—), KH0178: — (—) | -16,20 |
| KH0180 + KH0438 + KH0483 | 269 + 23167 + 76343 = 99779 | S3 (0,049; 1,000) | mismo lote (rango de catálogo) | KH0180: — (—), KH0438: -11,01 (80), KH0483: — (—) | -11,07 |
| KH0158 + KH0178 | 127 + 73 = 200 | S3 (0,050; 1,000) | mismo lote (rango de catálogo) | KH0158: — (—), KH0178: — (—) | -40,75 |
| KH0123 + KH0129 + KH0178 | 27754 + 12045 + 73 = 39872 | S3 (0,050; 1,000) | mismo lote (rango de catálogo) | KH0123: -13,99 (108), KH0129: -4,48 (30), KH0178: — (—) | -6,91 |
| KH0125 + KH0180 + KH0467 | 975 + 269 + 753 = 1997 | S3 (0,050; 1,000) | mismo lote (rango de catálogo) | KH0125: — (—), KH0180: — (—), KH0467: -71,44 (227) | -8,26 |
| KH0137 + KH0188 + KH0457 | 15647 + 400 + 4260 = 20307 | S3 (0,050; 1,000) | mismo lote (rango de catálogo) | KH0137: -61,32 (221), KH0188: -4,89 (33), KH0457: — (—) | -6,03 |
| KH0458 + KH0460 + KH0474 | 187 + 562 + 1269 = 2018 | S3 (0,050; 1,000) | mismo lote (rango de catálogo); mismo número de museo | KH0458: — (—), KH0460: -18,42 (134), KH0474: -135,95 (238) | -7,37 |
| KH0151 + KH0178 | 1961 + 73 = 2034 | S3 (0,051; 1,000) | mismo lote (rango de catálogo) | KH0151: — (—), KH0178: — (—) | -155,81 |
| KH0117 + KH0137 + KH0159 | 15196 + 15647 + 362158 = 393001 | S3 (0,051; 1,000) | mismo lote (rango de catálogo) | KH0117: — (—), KH0137: -61,32 (221), KH0159: -102,29 (234) | -19,87 |
| KH0123 + KH0162 + KH0168 | 27754 + 624 + 12286 = 40664 | S3 (0,051; 1,000) | mismo lote (rango de catálogo) | KH0123: -13,99 (108), KH0162: — (—), KH0168: 0,74 (5) | 7,55 |
| KH0110 + KH0114 + KH0161 | 131 + 700 + 19077 = 19908 | S3 (0,052; 1,000) | mismo lote (rango de catálogo) | KH0110: — (—), KH0114: — (—), KH0161: -113,10 (235) | -20,77 |
| KH0116 + KH0124 + KH0125 | 641 + 424 + 975 = 2040 | S3 (0,052; 1,000) | mismo lote (rango de catálogo); mismo número de museo; nota explícita | KH0116: — (—), KH0124: — (—), KH0125: — (—) | -31,31 |
| KH0124 + KH0160 + KH0184 | 424 + 8148 + 1275 = 9847 | S3 (0,052; 1,000) | mismo lote (rango de catálogo) | KH0124: — (—), KH0160: -24,08 (170), KH0184: — (—) | -24,59 |
| KH0129 + KH0137 + KH0168 | 12045 + 15647 + 12286 = 39978 | S3 (0,052; 1,000) | mismo lote (rango de catálogo) | KH0129: -4,48 (30), KH0137: -61,32 (221), KH0168: 0,74 (5) | -5,88 |
| KH0160 + KH0184 + KH0479 | 8148 + 1275 + 439 = 9862 | S3 (0,052; 1,000) | mismo lote (rango de catálogo) | KH0160: -24,08 (170), KH0184: — (—), KH0479: -10,64 (77) | -13,90 |
| KH0123 + KH0129 | 27754 + 12045 = 39799 | S3 (0,053; 1,000) | mismo lote (rango de catálogo) | KH0123: -13,99 (108), KH0129: -4,48 (30) | -6,94 |
| KH0117 + KH0129 + KH0168 | 15196 + 12045 + 12286 = 39527 | S3 (0,053; 1,000) | mismo lote (rango de catálogo) | KH0117: — (—), KH0129: -4,48 (30), KH0168: 0,74 (5) | -5,55 |
| KH0123 + KH0159 + KH0168 | 27754 + 362158 + 12286 = 402198 | S3 (0,053; 1,000) | mismo lote (rango de catálogo) | KH0123: -13,99 (108), KH0159: -102,29 (234), KH0168: 0,74 (5) | -2,66 |
| KH0130 + KH0177 + KH0474 | 556 + 200 + 1269 = 2025 | S3 (0,053; 1,000) | mismo lote (rango de catálogo) | KH0130: — (—), KH0177: — (—), KH0474: -135,95 (238) | -19,20 |
| KH0137 + KH0178 + KH0457 | 15647 + 73 + 4260 = 19980 | S3 (0,053; 1,000) | mismo lote (rango de catálogo) | KH0137: -61,32 (221), KH0178: — (—), KH0457: — (—) | -35,48 |
| KH0172 + KH0192 + KH0450 | 3846 + 9685 + 6511 = 20042 | S3 (0,053; 1,000) | mismo lote (rango de catálogo) | KH0172: -7,11 (51), KH0192: -13,74 (103), KH0450: -20,63 (153) | -8,21 |
| KH0125 + KH0481 | 975 + 36 = 1011 | S3 (0,054; 1,000) | mismo lote (rango de catálogo) | KH0125: — (—), KH0481: — (—) | — |
| KH0113 + KH0119 + KH0141 | 787 + 290 + 2875 = 3952 | S3 (0,054; 1,000) | mismo lote (rango de catálogo) | KH0113: -9,95 (72), KH0119: — (—), KH0141: -12,40 (90) | -3,23 |
| KH0131 + KH0141 + KH0168 | 4793 + 2875 + 12286 = 19954 | S3 (0,054; 1,000) | mismo lote (rango de catálogo) | KH0131: -37,51 (196), KH0141: -12,40 (90), KH0168: 0,74 (5) | -8,50 |
| KH0141 + KH0162 + KH0460 | 2875 + 624 + 562 = 4061 | S3 (0,054; 1,000) | mismo lote (rango de catálogo) | KH0141: -12,40 (90), KH0162: — (—), KH0460: -18,42 (134) | -7,56 |
| KH0260 + KH0264 | 23 + 64 = 87 | S2 (0,055; 1,000) | nota explícita | KH0260: — (—), KH0264: -17,67 (128) | -18,94 |
| KH0162 + KH0166 + KH0474 | 624 + 2118 + 1269 = 4011 | S3 (0,055; 1,000) | mismo lote (rango de catálogo) | KH0162: — (—), KH0166: — (—), KH0474: -135,95 (238) | -6,46 |
| KH0162 + KH0178 + KH0474 | 624 + 73 + 1269 = 1966 | S3 (0,055; 1,000) | mismo lote (rango de catálogo) | KH0162: — (—), KH0178: — (—), KH0474: -135,95 (238) | -14,43 |
| KH0355 + KH0356 + KH0357 | 27 + 29 + 168 = 224 | S5 (0,055; 1,000) | mismo lote (catálogo); mismo número de museo; nota explícita | KH0355: — (—), KH0356: -44,12 (205), KH0357: -100,46 (233) | -2,01 |
| KH0151 + KH0486 | 1961 + 59 = 2020 | S3 (0,056; 1,000) | mismo lote (rango de catálogo) | KH0151: — (—), KH0486: — (—) | -98,69 |
| KH0438 + KH0483 | 23167 + 76343 = 99510 | S3 (0,056; 1,000) | mismo lote (rango de catálogo) | KH0438: -11,01 (80), KH0483: — (—) | -12,94 |
| KH0130 + KH0166 + KH0474 | 556 + 2118 + 1269 = 3943 | S3 (0,056; 1,000) | mismo lote (rango de catálogo) | KH0130: — (—), KH0166: — (—), KH0474: -135,95 (238) | -3,95 |
| KH0132 + KH0155 + KH0180 | 5566 + 3977 + 269 = 9812 | S3 (0,056; 1,000) | mismo lote (rango de catálogo) | KH0132: — (—), KH0155: — (—), KH0180: — (—) | -79,47 |
| KH0178 + KH0181 | 73 + 325 = 398 | S3 (0,057; 1,000) | mismo lote (rango de catálogo) | KH0178: — (—), KH0181: — (—) | -22,30 |
| KH0116 + KH0180 + KH0482 | 641 + 269 + 1104 = 2014 | S3 (0,057; 1,000) | mismo lote (rango de catálogo) | KH0116: — (—), KH0180: — (—), KH0482: — (—) | -1,12 |
| KH0137 + KH0457 | 15647 + 4260 = 19907 | S3 (0,058; 1,000) | mismo lote (rango de catálogo) | KH0137: -61,32 (221), KH0457: — (—) | -18,90 |
| KH0125 + KH0438 + KH0483 | 975 + 23167 + 76343 = 100485 | S3 (0,058; 1,000) | mismo lote (rango de catálogo) | KH0125: — (—), KH0438: -11,01 (80), KH0483: — (—) | -12,21 |
| KH0438 + KH0479 + KH0483 | 23167 + 439 + 76343 = 99949 | S3 (0,058; 1,000) | mismo lote (rango de catálogo) | KH0438: -11,01 (80), KH0479: -10,64 (77), KH0483: — (—) | -14,47 |
| KH0117 + KH0119 + KH0457 | 15196 + 290 + 4260 = 19746 | S3 (0,059; 1,000) | mismo lote (rango de catálogo) | KH0117: — (—), KH0119: — (—), KH0457: — (—) | -4,38 |
| KH0114 + KH0161 | 700 + 19077 = 19777 | S3 (0,060; 1,000) | mismo lote (rango de catálogo) | KH0114: — (—), KH0161: -113,10 (235) | -52,93 |
| KH0184 + KH0467 | 1275 + 753 = 2028 | S3 (0,060; 1,000) | mismo lote (rango de catálogo) | KH0184: — (—), KH0467: -71,44 (227) | -65,33 |
| KH0283 + KH0286 | 36346 + 4181 = 40527 | S3 (0,060; 1,000) | mismo número de museo; nota explícita | KH0283: — (—), KH0286: — (—) | — |
| KH0123 + KH0129 + KH0486 | 27754 + 12045 + 59 = 39858 | S3 (0,060; 1,000) | mismo lote (rango de catálogo) | KH0123: -13,99 (108), KH0129: -4,48 (30), KH0486: — (—) | -6,79 |
| KH0117 + KH0141 + KH0166 | 15196 + 2875 + 2118 = 20189 | S3 (0,061; 1,000) | mismo lote (rango de catálogo) | KH0117: — (—), KH0141: -12,40 (90), KH0166: — (—) | -9,45 |
| KH0123 + KH0168 | 27754 + 12286 = 40040 | S3 (0,062; 1,000) | mismo lote (rango de catálogo) | KH0123: -13,99 (108), KH0168: 0,74 (5) | -9,47 |
| KH0167 + KH0172 | 146 + 3846 = 3992 | S3 (0,062; 1,000) | mismo lote (rango de catálogo) | KH0167: — (—), KH0172: -7,11 (51) | -6,98 |
| KH0356 + KH0357 | 29 + 168 = 197 | S3 (0,063; 1,000) | mismo lote (catálogo); mismo número de museo; nota explícita | KH0356: -44,12 (205), KH0357: -100,46 (233) | 4,71 |
| KH0137 + KH0179 + KH0457 | 15647 + 419 + 4260 = 20326 | S3 (0,064; 1,000) | mismo lote (rango de catálogo) | KH0137: -61,32 (221), KH0179: — (—), KH0457: — (—) | -12,98 |
| KH0119 + KH0123 + KH0168 | 290 + 27754 + 12286 = 40330 | S3 (0,065; 1,000) | mismo lote (rango de catálogo) | KH0119: — (—), KH0123: -13,99 (108), KH0168: 0,74 (5) | -6,59 |
| KH0090 + KH0091 + KH0093 | 108 + 101 + 445 = 654 | S5 (0,127; 1,000) | mismo lote (catálogo); nota explícita | KH0090: -16,51 (119), KH0091: -26,65 (177), KH0093: — (—) | -15,83 |
| KH0089 + KH0090 + KH0091 | 66 + 108 + 101 = 275 | S5 (0,130; 1,000) | mismo lote (catálogo); nota explícita | KH0089: — (—), KH0090: -16,51 (119), KH0091: -26,65 (177) | -14,03 |

### Lotes citados en FINDINGS (F9, F16)

| Conjunto | Totales | Vinculado | S1 | S2 | S3 | LR conjunto |
|---|---|---|---|---|---|---|
| KH0123 + KH0168 | 27754 / 12286 | mismo lote (rango de catálogo) | no | no | sí | -9,47 |
| KH0358 + KH0359 | 12487 / 10908 | mismo lote (catálogo); mismo número de museo | no | no | no | -8,65 |
| KH0358 + KH0365 | 12487 / 201 | mismo lote (catálogo); mismo número de museo | no | no | no | -10,18 |
| KH0359 + KH0365 | 10908 / 201 | mismo lote (catálogo); mismo número de museo | no | no | no | -5,53 |
| KH0479 + KH0480 | 439 / 401 | mismo número de museo; nota explícita | no | sí | no | 0,41 |
| KH0479 + KH0481 | 439 / 36 | mismo número de museo | no | no | no | -10,76 |
| KH0479 + KH0482 | 439 / 1104 | mismo número de museo | no | no | no | -10,95 |
| KH0480 + KH0481 | 401 / 36 | mismo número de museo; nota explícita | no | no | no | 0,52 |
| KH0480 + KH0482 | 401 / 1104 | mismo número de museo; nota explícita | no | sí | no | -0,77 |
| KH0481 + KH0482 | 36 / 1104 | mismo número de museo | no | no | no | -82,48 |
| KH0123 + KH0466 | — | sin total utilizable | | | | |
| KH0168 + KH0466 | — | sin total utilizable | | | | |

## Solape con los candidatos v3

Top 10 v3 (LR variante original, universo principal): KH0433, KH0246, KH0424, KH0042, KH0168, KH0568, KH0581, KH0480, KH0104, KH0502.

- Con jerarquía de sumas (q < 0,1): ninguno.
- En algún conjunto vinculado: KH0168, KH0581, KH0480.
- En algún conjunto que encaja: KH0168, KH0480.

Conjuntos con mayor LR combinado (concatenado):

| Miembros | LR conjunto | LR máx. de un miembro | Encaja |
|---|---|---|---|
| KH0159 + KH0162 + KH0168 | 16,84 | 0,74 | no |
| KH0129 + KH0162 + KH0168 | 15,98 | 0,74 | no |
| KH0113 + KH0162 + KH0168 | 15,94 | 0,74 | no |
| KH0137 + KH0162 + KH0168 | 13,67 | 0,74 | no |
| KH0141 + KH0162 + KH0168 | 13,66 | 0,74 | no |
