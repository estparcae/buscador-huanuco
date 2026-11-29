# Ranking por robustez · Escéptico iter 3

Script: `explore/esceptico_iter3.py` (500 mezclas por ataque, p condicional con mínimo 20 mezclas evaluables). Solución probada: v2 (sin no colgantes, sin grupo 0).

Ataques: (a) orden invertido p<0,05 · (b) top 10 validado en ≥75 % de 16 pesos · (c) mezcla por grupos enteros p<0,05 · (d) top 10 por z entre los 90 registros con p · (e) p<0,05 con semillas 1549, 7 y 2026 · (f) p_esp<0,05 frente a las 179 permutaciones de sumas · (g) bandera de registro diminuto (<20 colgantes o ≥4 grupos de una cuerda en la ventana; no cuenta).
Veredicto: CONFIRMADO ≥4 de 6, DÉBIL 2–3, RECHAZADO ≤1. Orden: ataques que pasa, p_esp, puntaje.

| # | KH | Puntaje | (a) p inv | (b) top5 / top10 | (c) p grupos | (d) z (puesto) | (e) p 1549 / 7 / 2026 | (f) p_esp | (g) | Pasa | Veredicto |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | KH0494 | 0.618 | 0.008 | 0 % / 94 % | 0.050 | 3.96 (2) | 0.002 / 0.002 / 0.004 | 0.033 | — (41 col., 1 de 1) | 6/6 abcdef | CONFIRMADO |
| 2 | KH0008 | 0.696 | 0.994 | 75 % / 81 % | 0.008 | 3.53 (3) | 0.007 / 0.002 / 0.002 | 0.017 | — (136 col., 1 de 1) | 5/6 -bcdef | CONFIRMADO |
| 3 | KH0480 (objeto compuesto VA 42607 con KH0479, KH0481, KH0482 (F9)) | 0.667 | 0.529 | 56 % / 94 % | 0.025 | 2.90 (5) | 0.007 / 0.013 / 0.007 | 0.050 | — (72 col., 0 de 1) | 4/6 -bcde- | CONFIRMADO |
| 4 | KH0131 | 0.611 | 0.018 | 12 % / 69 % | 0.012 | 3.36 (4) | 0.002 / 0.002 / 0.004 | 0.050 | diminuto (11 col., 4 de 1) | 4/6 a-cde- | CONFIRMADO |
| 5 | KH0408 | 0.638 | 0.076 | 44 % / 100 % | 0.016 | 5.00 (1) | 0.002 / 0.002 / 0.002 | 0.289 | — (41 col., 0 de 1) | 4/6 -bcde- | CONFIRMADO |
| 6 | KH0321 | 0.641 | 0.007 | 12 % / 94 % | 0.186 | 2.61 (6) | 0.005 / 0.005 / 0.005 | 0.689 | — (146 col., 0 de 1) | 4/6 ab-de- | CONFIRMADO |
| 7 | KH0123 | 0.678 | 0.137 | 75 % / 75 % | 0.037 | 1.90 (10) | 0.034 / 0.035 / 0.044 | 0.700 | — (287 col., 0 de 1) | 4/6 -bcde- | CONFIRMADO |
| 8 | KH0507 | 0.574 | 0.092 | 0 % / 31 % | 0.003 | 1.93 (9) | 0.030 / 0.026 / 0.065 | 0.011 | — (158 col., 1 de 1) | 3/6 --cd-f | DÉBIL |
| 9 | KH0168 | 0.655 | 0.113 | 31 % / 75 % | 0.279 | 1.96 (8) | 0.026 / 0.032 / 0.012 | 0.100 | — (80 col., 1 de 1) | 3/6 -b-de- | DÉBIL |
| 10 | KH0536 | 0.674 | 0.050 | 69 % / 69 % | 0.076 | 1.97 (7) | 0.038 / 0.034 / 0.040 | 0.178 | diminuto (13 col., 6 de 1) | 3/6 a--de- | DÉBIL |
| 11 | KH0081 | 0.600 | 0.538 | 19 % / 38 % | 0.002 | 1.60 (13) | 0.047 / 0.048 / 0.050 | 0.700 | — (215 col., 0 de 1) | 2/6 --c-e- | DÉBIL |
| 12 | KH0358 | 0.687 | 0.178 | 50 % / 56 % | 0.030 | 1.82 (11) | 0.042 / 0.042 / 0.052 | 0.122 | — (145 col., 0 de 1) | 1/6 --c--- | RECHAZADO |
| 13 | KH0443 | 0.631 | 0.034 | 19 % / 31 % | 0.464 | 1.64 (12) | 0.045 / 0.039 / 0.073 | 1.000 | — (21 col., 2 de 1) | 1/6 a----- | RECHAZADO |

Top 5 robusto: KH0494, KH0008, KH0480, KH0131, KH0408; 6.º KH0321.
Top 5 v2 por puntaje: KH0008, KH0358, KH0123, KH0536, KH0480; 6.º KH0168.
Comunes: KH0008, KH0480. Salen: KH0123, KH0358, KH0536. Entran: KH0131, KH0408, KH0494.

