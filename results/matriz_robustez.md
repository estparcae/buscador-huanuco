# Matriz de robustez de los candidatos

Una sola corrida reproducible: `python3 explore/matriz_robustez.py --data <corpus>` (2,6 min, semilla 1549, solo librería estándar). Solución probada: v2 (sin cuerdas no colgantes, sin grupo 0, p condicional con al menos 20 mezclas evaluables).

Orden de las filas: el ranking por robustez de F14 (el 6.º, KH0321, es la comparación).

| # | KH | Puntaje | p mezclas (evaluables) | q BH | p_esp | Al revés (evaluables) | Grupos enteros | Corridas | Color grueso | Pesos (top 5) | Colgantes / grupos de 1 | Ataques | Punto débil |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | KH0494 (Incahuasi) | 0,618 | ✓ 0,0015 (2000) | ✓ 0,034 | ✓ 0,033 | ✓ 0,0060 (500) | ✓ 0,045 | ✓ 0,0035 | ✗ 0,278 | ✗ 0 % | 41 / 1 | **6/8** | color grueso p 0,278; top 5 en 0 % de los pesos (top 10 en 94 %); al límite: mezcla por grupos p 0,045 |
| 2 | KH0008 (NMAI, sin procedencia) | 0,696 | ✓ 0,0022 (1856) | ✓ 0,034 | ✓ 0,017 | ✗ 0,987 (468) | ✓ 0,0045 | ✓ 0,0027 | ✗ 0,453 | ✓ 75 % | 136 / 1 | **6/8** | al revés p 0,987; color grueso p 0,453 |
| 3 | KH0480 (Pachacamac, objeto VA 42607) | 0,667 | ✓ 0,0017 (577) | ✓ 0,034 | ✗ 0,050 | ✗ 0,480 (99) | ✓ 0,011 | ✓ 0,0035 | ✓ 0,024 | ✓ 56 % | 72 / 0 | **6/8** | p_esp 0,050; al revés p 0,480; solo 577 de 2000 mezclas evaluables |
| 4 | KH0131 (Ica) | 0,611 | ✓ 0,0010 (2000) | ✓ 0,034 | ✗ 0,050 | ✓ 0,0040 (500) | ✓ 0,012 | ✓ 0,0020 | ✓ 0,0005 | ✗ 12 % | 11 / 4 | **6/8** | p_esp 0,050; top 5 en 12 % de los pesos (top 10 en 69 %); pequeño (11 colgantes, 4 grupos de una cuerda en la ventana) |
| 5 | KH0408 | 0,638 | ✓ 0,0005 (2000) | ✓ 0,034 | ✗ 0,289 | ✓ 0,0499 (500) | ✓ 0,012 | ✓ 0,0005 | ✓ 0,0005 | ✗ 44 % | 41 / 0 | **6/8** | p_esp 0,289; top 5 en 44 % de los pesos (top 10 en 100 %); al límite: al revés p 0,0499 |
| 6 | KH0321 | 0,641 | ✓ 0,0023 (880) | ✓ 0,034 | ✗ 0,689 | ✓ 0,0064 (156) | ✗ 0,213 | ✓ 0,0096 | ✗ 0,097 | ✗ 12 % | 146 / 0 | **4/8** | p_esp 0,689; mezcla por grupos p 0,213; color grueso p 0,097; top 5 en 12 % de los pesos (top 10 en 94 %); solo 880 de 2000 mezclas evaluables |
| 7 | KH0123 | 0,678 | ✓ 0,048 (817) | ✗ 0,377 | ✗ 0,700 | ✗ 0,149 (214) | ✓ 0,016 | ✓ 0,049 | ✓ 0,0071 | ✓ 75 % | 287 / 0 | **5/8** | q BH 0,377; p_esp 0,700; al revés p 0,149; solo 817 de 2000 mezclas evaluables; al límite: p 0,048 frente a sus mezclas, nulo por corridas p 0,049 |
| 8 | KH0507 | 0,574 | ✓ 0,037 (648) | ✗ 0,377 | ✓ 0,011 | ✗ 0,096 (145) | ✓ 0,0017 | ✗ 0,070 | ✓ 0,048 | ✗ 0 % | 158 / 1 | **4/8** | q BH 0,377; al revés p 0,096; nulo por corridas p 0,070; top 5 en 0 % de los pesos (top 10 en 31 %); solo 648 de 2000 mezclas evaluables; al límite: color grueso p 0,048 |

**Cómo leer cada columna.** p mezclas: 2.000 reordenamientos de las cuerdas dentro del registro (entre paréntesis, cuántos se pudieron puntuar). q BH: Benjamini-Hochberg sobre los 90 registros que tienen p en v2 (con 500 mezclas), usando la p a 2.000 de cada uno; las 2.000 mezclas se corrieron en los 103 evaluables. p_esp: el puntaje con las sumas de Huánuco frente a las 179 permutaciones de esas mismas sumas. Al revés: el registro leído en el otro sentido (500 mezclas; entre paréntesis, las evaluables). Grupos enteros: se mueven grupos completos, con su orden interno. Corridas: se mueven juntas las cuerdas contiguas con el mismo valor. Color grueso: tres familias (claro, oscuro, color) también para el modelo (los colores de QU1001 son códigos Ascher elegidos en la reconstrucción moderna; el testimonio de 1549 no registra colores y las bases solo declaran ilustrativo el espaciado). Pesos: en cuántas de 16 combinaciones de pesos queda en el top 5 validado (500 mezclas). ✓ = supera el ataque (p < 0,05; q < 0,1; pesos ≥ 50 %).

## Lectura

Ningún candidato supera los 8 ataques; el que más supera llega a 6 de 8 (KH0494, KH0008, KH0480, KH0131, KH0408). Todos ganan a sus propias mezclas, así que su orden de valores no es casual dentro de cada quipu, pero eso solo dice que el quipu tiene estructura, no que copie a Huánuco. La prueba más exigente es la especificidad: solo 3 de los 8 puntúan mejor con las sumas de Huánuco que con las mismas sumas en otro orden (p_esp < 0,05: KH0494, KH0008, KH0507); KH0480 y KH0131 quedan en p_esp 0,050, justo en el umbral, no por debajo. Los específicos tienen cada uno un punto frágil: KH0494 pierde la especificidad sin color (p_esp 0,139, F25/F28), cae con color grueso (p 0,278) y no entra al top 5 con ninguna de las 16 combinaciones de pesos (top 10 en 94 %); KH0008 conserva la especificidad sin color (p_esp 0,017), pero frente a sus mezclas lo distingue solo el color (sin color p 0,535, F25/F28; color grueso p 0,453); KH0507 no resiste la corrección por comparaciones múltiples (q 0,377). Sin color, KH0480 se aleja del umbral (p_esp 0,050 → 0,133, F25/F28). El orden invertido de KH0480 (p 0,480) sale de solo 99 de 500 mezclas evaluables. Los colores en juego son los de la reconstrucción moderna de QU1001, no datos del testimonio de 1549. Por eso los presentamos como candidatos condicionales, cada uno con su punto débil a la vista, y no como copias del modelo: el parecido es de formato contable (sumas por bloque, pares, números redondos), no prueba de que registren lo mismo que la visita de 1549.

## Diferencias con loop/FINDINGS.md

El resto de las cifras de F14, F18, F20 y F21 se reproduce dentro de la tolerancia (25 % o 0,005, del mismo lado de 0,05; pesos ±1 punto). Lo que difiere es el orden invertido, que F14 corrió con otra corriente aleatoria:

- KH0131 p_inv: F14 (500 mezclas, otra corriente aleatoria) 0,018, ahora 0,0040
- KH0408 p_inv: F14 (500 mezclas, otra corriente aleatoria) 0,076, ahora 0,0499

KH0408 al revés queda justo bajo 0,05 con esta semilla y sobre 0,05 en F14: ese ataque es un empate para KH0408, no un aprobado firme.
