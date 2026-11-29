# 5.º frente a 6.º del ranking por robustez: KH0408 y KH0321

Fuente del orden: `loop/robustez_iter3.md` (Escéptico iter 3, F14). Regla de orden declarada: ataques que pasa, después p_esp (especificidad frente a las 179 permutaciones de las sumas), después puntaje.

## Quiénes son

| | KH0408 (5.º) | KH0321 (6.º) |
|---|---|---|
| Alias, procedencia | UR169, Ica Valley, near Callango | UR085, sin dato (no es de Santa, F9) |
| Colgantes (v2) | 41 | 146 |
| Disposición de la mejor ventana | modelo | contigua |
| Puntaje | 0,638 | 0,641 |
| Categorías que coinciden (±5 pts) | 5 de 6 | 3 de 6 |

## Los seis ataques (F14)

| Ataque | KH0408 | KH0321 | Quién gana |
|---|---|---|---|
| (a) orden invertido, p < 0,05 | 0,076 ✗ | 0,007 ✓ | KH0321 |
| (b) top 10 en ≥ 75 % de 16 pesos | 100 % ✓ | 94 % ✓ | empate (ambos pasan) |
| (c) mezcla por grupos enteros, p < 0,05 | 0,016 ✓ | 0,186 ✗ | KH0408 |
| (d) z frente a sus mezclas (puesto) | 5,00 (1.º) ✓ | 2,61 (6.º) ✓ | empate (ambos pasan; KH0408 más alto) |
| (e) tres semillas, p < 0,05 | 0,002 / 0,002 / 0,002 ✓ | 0,005 / 0,005 / 0,005 ✓ | empate |
| (f) p_esp < 0,05 | 0,289 ✗ | 0,689 ✗ | ninguno pasa |
| **Ataques que pasa** | **4/6 (b c d e)** | **4/6 (a b d e)** | **empate** |

## Qué evidencia decidió el orden

1. **Empate en ataques (4 de 6 cada uno), pero no en los mismos.** KH0408 resiste la mezcla por grupos enteros (cada grupo se mueve completo, con su orden interno: p 0,016) y KH0321 no (0,186): en KH0321 el mismo contenido de grupos, puesto en otro orden, puntúa casi igual, así que el orden de sus grupos no aporta a la señal; en KH0408 sí. KH0321 a cambio resiste leer el quipu al revés (0,007) y KH0408 no (0,076).
2. **El desempate fue la especificidad.** p_esp 0,289 frente a 0,689: ninguno es propio de Huánuco, pero en KH0321 cerca del 69 % de los modelos falsos (mismas sumas en otro orden) puntúan igual o más que Huánuco; en KH0408, cerca del 29 %.
3. **El puntaje iba al revés.** KH0321 puntúa más (0,641 frente a 0,638); por puntaje solo, el orden se invertiría. La diferencia es mínima (0,003).
4. **La evidencia posterior refuerza el orden.** F18 (2.000 mezclas): KH0408 es el único de los 13 que pasa Bonferroni. F20 (familias de color gruesas: claro / oscuro / color): KH0408 sube a p 0,0005 y KH0321 cae, es decir, KH0408 no depende del color fino y KH0321 sí.
5. **En las cuerdas.** KH0408 tiene seis grupos de 5 colgantes y coinciden 5 de 6 proporciones; KH0321 coincide en 3 de 6, con grupos de 9 a 27 colgantes y en la disposición contigua [1 2 6][3 4 7], que no es la de la ficha.

| Grupo | Modelo | KH0408: suma (proporción) | KH0321: suma (proporción) |
|---|---|---|---|
| 1 | 20,6 % | 28 (19,0 %) ✓ | 5.500 (18,1 %) ✓ |
| 2 | 18,0 % | 32 (21,8 %) ✓ | 2.119 (7,0 %) ✗ |
| 3 | 20,6 % | 21 (14,3 %) ✗ | 5.338 (17,5 %) ✓ |
| 4 | 14,9 % | 20 (13,6 %) ✓ | 6.227 (20,5 %) ✗ |
| 6 | 12,9 % | 23 (15,6 %) ✓ | 6.909 (22,7 %) ✗ |
| 7 | 12,9 % | 23 (15,6 %) ✓ | 4.330 (14,2 %) ✓ |

## Lo que no cambia

Ninguno de los dos es candidato a «registrar lo mismo» que Huánuco: ambos superan a sus propias mezclas, pero los modelos falsos los explican igual o mejor. Por eso quedan fuera de los cuatro candidatos condicionales y se muestran como ejemplo de estructura regular de quipu, no específica.

Fichas: [KH0408](KH0408.md) · [KH0321](KH0321.md) · [modelo](QU1001.md).
