# Estado del loop

Ventana: viernes 27-nov 23:57 → sábado 28-nov 09:00 (America/Lima). Tarea programada: trig_01LJGCt38XoXL2qD1YgMFVnC (cada hora a las :07, 01:07–08:07 Lima)
Iteración actual: FINAL (08:08) — loop cerrado; ver RESUMEN.md. Las líneas «EN PRUEBA» de abajo son historial: todas tienen veredicto en «Cerradas».

## Solución vigente: v2 (01:35)
Sin no colgantes, sin grupo 0, p condicional (≥20 mezclas evaluables), 500 mezclas. Top 5: KH0008, KH0358, KH0123, KH0536, KH0480; 6.º KH0168. 13 validados, 3 con q < 0,1; hay exceso con umbrales fijos pero no propio de Huánuco (F13). Ver F10 y F13.

## Para la iteración final (08:07)
- Escéptico final: revisar todo PROPUESTO/EN PRUEBA; aplicar los pendientes de F28 (Lectura de la matriz en `explore/matriz_robustez.py` + regenerar `results/matriz_robustez.*`; fichas de KH0494 y KH0008 en `explore/fichas.py` + regenerar; nota del p invertido de KH0480 con 99 mezclas; pesos de KH0494).
- Revisar `loop/pitch_v2.md` contra F25/F27/F28 (KH0008 conserva p_esp sin color; colores = reconstrucción, no «ilustrativos»).
- Correr `run.py`, regenerar `viewer/data.json` (incluye la matriz), republicar el visor, escribir `loop/RESUMEN.md`, actualizar README, borrar la tarea programada trig_01LJGCt38XoXL2qD1YgMFVnC.

## Prioridad para la iter 7 (06:07) [cerrada]
1. Explorador A (permiso explícito para tocar `viewer/` y `run.py`): llevar al visor la matriz de ataques (pestaña Validación) y el punto débil de cada candidato (panel de detalle), leyendo `results/matriz_robustez.json`; correr `run.py` (incluye el arreglo del conteo global) y regenerar `viewer/data.json`. No republicar: lo hace el coordinador.
2. Explorador B: pistas nuevas sin color (F25): KH0507, KH0164, KH0104 — fichas, procedencia, matriz de ataques; ¿alguno resiste también con color fino? Solo como sensibilidad declarada.
3. Escéptico: revisar `loop/pitch_borrador.md` contra FINDINGS F0–F26 y actualizarlo con F25 (dependencia del color) en un archivo nuevo `loop/pitch_v2.md`; marcar toda frase que sobreafirme.
4. Verificador (iter impar): cifras de `results/matriz_robustez.md`, `results/fichas/*.md` y README contra los scripts y FINDINGS.

## Candidatos condicionales vigentes (síntesis iter 5)
KH0494, KH0008, KH0480, KH0131: ninguno resiste todo; ver la síntesis al final de FINDINGS.md.

## Prioridad para la iter 6 (05:07) — empieza la preparación de la demo
1. Explorador A · Matriz de ataques: un script `explore/matriz_robustez.py` que junte, para KH0494, KH0008, KH0480, KH0131, KH0408, KH0321, KH0123, KH0507, todos los ataques (F14, F18, F20, F21) en una tabla reproducible `results/matriz_robustez.md` y un JSON para el visor.
2. Explorador B · Fichas cuerda por cuerda de KH0494, KH0008, KH0480, KH0131 frente a QU1001: grupo del modelo, cuerdas, valores, colores, faltantes, proporción; en `results/fichas/*.md`.
3. Escéptico · Variante sin color (estructura 0,67 + patrones 0,33) como sensibilidad declarada: ranking, p condicional 2.000 y p_esp para los 8; ¿quién queda?
4. Etnohistoriador (iter par) · Borrador del relato del pitch (5 min) con las frases verificadas y el orden: modelo → método → candidatos condicionales → por qué no es casualidad / por qué no es específico → límites.

## Finalistas vigentes (F18) [superado por la síntesis iter 5]
Candidatos fuertes: KH0494 (Incahuasi) y KH0008 (con reparo de color). En el límite: KH0480, KH0131. No específicos: KH0408, KH0321.

## Prioridad para la iter 5 (04:07)
1. [P1] H32 · Hermanos de sitio: ¿el patrón sale en los quipus del mismo lote que KH0494 (KH0491–KH0497, UR267A/B) y que KH0408 (Callango: AS190–197, KH0425)? Si sale en todo el lote, es rasgo del archivo o del registrador.
2. [P1] H13 · Color y observador: KH0008 supera sus mezclas por el color. ¿Depende de los códigos de un registrador (AS vs UR)? Repetir con familias de color gruesas (claro/oscuro/color) y ver si KH0008 se sostiene.
3. Escéptico: H33 nulo que conserve los pares iguales para M3 y M5 (F15) + re-chequeo de KH0494 y KH0008 con ese nulo y con el nulo por grupos a 2.000.
4. Verificador (iter impar): revisar README «Resultados», frases de `etnohistoria_iter4.md` y cifras de F14–F18.
5. Desde la iter 6: preparar entregables de demo (tabla cuerda por cuerda de KH0494 y KH0008 contra Huánuco; comparación 5.º vs 6.º; gráfico de controles).

## Ranking por robustez vigente (F14)
KH0494, KH0008, KH0480, KH0131, KH0408; 6.º KH0321. El ranking por puntaje de `results/top.md` sigue siendo el de `run.py`; el usuario decide cuál es el oficial (pregunta abierta). La iteración final debe dejar los dos claros.

## Prioridad para la iter 4 (03:07)
1. [P1] Motivos propios de Huánuco (H08 cierres gemelos 500/500 con color mezclado, H09 subsidiarias pequeñas sobre un par igual, H10 series de tres colores y alternancia a-b-a-b): frecuencia en el corpus frente a mezclas Y frente a los mismos motivos en modelos de control. Es la vía que queda para una señal específica.
2. [P2] H27 objeto VA 42607 (KH0479–KH0482) leído como uno + H05 lecturas de nudos dudosas en el top de robustez (tabla accepted_knot de Large).
3. Escéptico: H28 (2.000 mezclas y p_esp con controles Dirichlet además de permutaciones para el top 6 de robustez, FDR con p mínimo 0,0005) + H31 (exploratorio de F11: ¿Incahuasi tiene más casos específicos? prueba fuera de muestra: solo la mitad de Incahuasi no mirada… si no hay forma limpia, declararlo).
4. Etnohistoriador (iter par): KH0494, KH0131, KH0408, KH0321, KH0507; qué registran los quipus de Incahuasi (Urton y Chu 2015), relación con un registro de servicios.

## Prioridad para la iter 3 (02:07) [cerrada]
1. Escéptico sobre v2 (`run.py` actual): orden invertido, pesos, mezcla por grupos, z por tamaño, p_esp con las 179 permutaciones completas para el top 10, y semillas. Veredicto por candidato.
2. [P1] H30 · Control positivo: ¿los quipus administrativos por consenso (Puruchuco/Huaquerones, Incahuasi, Santa; ver F9) puntúan o validan más que el resto? Si no, la firma no captura el género.
3. [P1] H06 · Re-agrupar para rescatar los 277 registros con menos de 6 grupos (espaciado medido en Large, cambios de color); declarar la regla antes.
4. [P2] H27 · Leer KH0479–KH0482 (VA 42607) como un solo objeto.
5. Verificador (iter impar): H22 (fuente y cifras de la visita de 1549) y revisión de README/top.md v2.

## Línea base (iteración 0)

Firma de dos bloques sobre grupos `okr_group_id`, 200 mezclas por registro, 20 modelos de control. Top 5 validado (p < 0,05): KH0008, KH0359, KH0007, KH0358, KH0123; 6.º KH0243. Evaluados 102 de 587. Control negativo: Huánuco 14.º de 21 (la señal no es específica). Ver `results/top.md`.

## Backlog de aristas (P1 = puede cambiar o invalidar el top 5)

### Datos y lectura
- [P1] H01 · Duplicados y pares: ¿hay registros del mismo quipu (dos investigadores, dos KH) o «quipus hermanos» con datos casi iguales? KH0358 y KH0359 son ambos de Paracas en Gotemburgo y están en el top 5: ¿son el mismo patrón contado dos veces?
- [P1] H02 · Cuerdas que no son colgantes: el nivel 1 incluye top cords (`okr_classification` T, TPA), marcadores (M), nudos (K), lazos (PA). Excluirlas cambia grupos y sumas. Recalcular el top 5 sin ellas.
- [P1] H03 · Sentido de lectura: `recorded_order` puede ir en el sentido inverso al del modelo. Probar el registro invertido.
- [P1] H04 · Sensibilidad «vacío = cero» (`no_knots`): ¿cuántos de los 220 no evaluados entran, y cambia el top 5? Solo como sensibilidad.
- [P2] H05 · Errores de nudos: `invalid_contribution`, nudos largos de una vuelta, ochos. ¿Cuántas cuerdas del top 5 dependen de lecturas dudosas (tabla `accepted_knot` de Large)?
- [P2] H06 · Grupos re-derivados: el `okr_group_id` depende del criterio de cada investigador. Re-segmentar por espaciado medido (Large: `ATTACH_POS`) y por cambios de color; rescatar los 265 registros con menos de 6 grupos.

### Firma específica de Huánuco (para superar al control negativo)
- [P1] H07 · Cuerdas de suma: ¿hay una cuerda superior o colgante cuyo valor es la suma de un bloque (≈ estatal, local o el total) en los candidatos? Ascher llama a esto relaciones de suma; sería evidencia propia de un quipu de planificación.
- [P1] H08 · Cierres gemelos: dos grupos de una cuerda con el mismo valor, al final y separados (500 / 500), con color mezclado (W:KB). Medir su frecuencia en el corpus y en mezclas.
- [P2] H09 · Subsidiarias pequeñas sobre un par igual (150 + 10, 150 + 20, azules): frecuencia real vs nula.
- [P2] H10 · Series de tres del mismo color (las bases lo señalan) y la alternancia 120/60/120/60.
- [P2] H11 · Valores exactos a escala: tramos con 400, 400, 150, 150, 200, 200 (o ×1/10) en cualquier registro; canal de secuencia con su propio control negativo.
- [P2] H12 · Total 4000 = cuatro waranqas: ¿registros o conjuntos de una misma procedencia cuyo total ronda 1000, 2000 o 4000 a alguna escala?

### Color
- [P2] H13 · Variabilidad del observador: los códigos Ascher dependen de quién registró (AS, UR, otros). ¿El componente de color favorece a un investigador? Repetir el puntaje solo con familias (claro / oscuro / color).
- [P2] H14 · Colores mezclados (`:` jaspeado, `-` torcido) como corchetes de bloque: ¿abren o cierran bloques más que lo esperado?
- [P3] H15 · Paleta por procedencia: ¿los candidatos comparten paleta con quipus incas de Pachacamac, Puruchuco o Incahuasi?

### Validación
- [P1] H16 · Robustez del ranking: recorrer una grilla de pesos (estructura / patrones / color) y de tolerancia (±3, ±5, ±8 puntos). ¿Qué candidatos se quedan siempre en el top 5?
- [P1] H17 · Otros nulos: mezcla de grupos enteros (conserva el orden interno), mezcla entre registros del mismo tamaño, modelos aleatorios con sumas sorteadas (no solo permutadas).
- [P2] H18 · Tamaño del quipu: ¿el puntaje máximo crece con el número de ventanas? Ajustar por número de ventanas (puntaje z frente a sus mezclas) y comparar rankings.
- [P2] H19 · Comparaciones múltiples: con 102 registros y dos disposiciones, ¿cuántos falsos positivos se esperan con p < 0,05? Reportar FDR.

### Contexto
- [P2] H20 · Cronología y región de los candidatos (Paracas, Ica, NMAI sin procedencia): ¿son incas? Un quipu preinca no puede ser del género de una visita de 1549.
- [P2] H21 · Censos de Santa (Medrano y Urton): quipus coloniales ligados a documentos. ¿Cómo puntúan? Son el mejor análogo publicado.
- [P3] H22 · Verificar la ficha: los valores de QU1001 contra el extracto de la visita de 1549 y Murra (cuerda 7 «3 de cada 100», cuerda 8 «60 y 60», sal «60, 40 o 50»).

## Tomadas
(iter 1 cerrada; ver Cerradas)

## Prioridad para la iter 2 (01:07)
1. Escéptico sobre la versión SIN no colgantes (F2): repetir orden invertido, pesos, mezcla por grupos, z por tamaño. Decide si F2 entra a `quipu/`.
2. [P1] H23 · Nulo específico de Huánuco: para cada registro, ¿el puntaje con Huánuco supera al de los modelos de control (sumas permutadas y sumas sorteadas)? p por registro = parte de controles con puntaje ≥ Huánuco. Es la prueba que hoy falta.
3. [P1] H24 · Sentido de lectura como parte de la regla: decidir por convención (el orden registrado) y reportar el invertido como sensibilidad, o probar ambos y corregir por dos pruebas.
4. [P1] H07 · Cuerdas de suma: ya se vio que las cuerdas superiores repiten sumas de grupo (Ascher). Buscar cuerdas que sumen un BLOQUE (estatal, local, total) en candidatos sin no colgantes.
5. Etnohistoriador (iter par): cronología y región de KH0008, KH0123, KH0243, KH0536, KH0480, KH0359, KH0583, KH0408.

## Guía oficial «Cómo reconstruir un quipu» (PDF de la organización)
Ruta: /root/.claude/uploads/b5234765-46f2-5943-8594-f66c7a18e998/d4a3f7cb-guia-reconstruir-un-quipu.pdf
- Filtrar cada ficha por QU y por KH (record_index); ordenar por recorded_order; subsidiarias por parent_cord_id con orden local.
- Las cuerdas T salen hacia arriba (apoya F2). El visor ya las dibuja así.
- group_spacing_cm es la distancia DESPUÉS del grupo; leerla una vez por grupo; ceros registrados son ceros; vacíos no se estiman.
- Agrupar con okr_group_id > 0.
- Medium para estructura; Large para longitudes y posiciones de nudos.

## Aristas nuevas (iter 1)
- [P2] H29 · okr_group_id = 0: 103 cuerdas de nivel 1 en 5 registros. La guía agrupa solo con > 0: hoy `signature.groups_of` trata el 0 como un grupo. Revisar si alguno está entre los evaluados.
- H25 · KH0583 vuelve al revés (0,790, p 0,03).
- H26 · KH0536 domina con más peso en estructura; KH0408 y KH0480 fuertes por z.
- H27 · KH0480 y KH0482 son partes del mismo objeto (VA42607): ¿leerlos juntos como un solo quipu?
- H28 · Subir las mezclas a 1000 en los finalistas para que Bonferroni/FDR sea posible (p mínimo 0,001).

## Tomadas iter 8 (07:08)
- Pendientes de F28 en matriz y fichas · Explorador A.
- Pitch v3 (F27–F29) · Escéptico.

## Tomadas iter 7 (06:08)
- Visor con matriz · Explorador A. Pistas sin color (KH0507, KH0164, KH0104) · Explorador B (sensibilidad). Pitch v2 · Escéptico. Verificación de matriz, fichas y README · Verificador.

## Tomadas iter 6 (05:08)
- Matriz de ataques · Explorador A (entregable de demo).
- Fichas cuerda por cuerda · Explorador B (entregable de demo).
- H34 · EN PRUEBA · Escéptico · criterio: variante sin color (estructura 0,67, patrones 0,33, color 0), declarada como sensibilidad; mismo p condicional (2.000 mezclas para los 8 candidatos, 500 para el resto) y p_esp con 179 permutaciones. Un candidato «no depende del color» si en esta variante sigue con p < 0,05 y p_esp < 0,05.
- Etnohistoriador iter 6 · borrador del relato del pitch.

## Tomadas iter 5 (04:08)
- H32 · EN PRUEBA · Explorador A · criterio: lotes L1 = Incahuasi KH0491–KH0497 (+ los «match» UR267A/B si están), L2 = Callango (KH0408 y hermanos AS190–AS197, KH0425 según metadatos). Para cada lote: evaluables, p condicional (500 mezclas), p_esp (179 permutaciones), puntaje. «Rasgo de lote» si ≥ 50 % de los evaluables del lote validan; «rasgo del cordón» si solo el candidato valida.
- H13 · EN PRUEBA · Explorador B · criterio: re-puntuar con familias de color gruesas (claro = W y Bc; oscuro = Bo, Z, M; color = H, G, L, R, N, Y) en lugar de familias finas; KH0008 se sostiene si sigue con p < 0,05 (2.000 mezclas) y en el top 5 por robustez. Además, desempeño del componente de color por registrador (prefijo del alias: AS, UR, otros).
- Escéptico iter 5 · H33 nulo que conserva pares iguales para M3/M5 + KH0494 y KH0008 con mezcla por grupos a 2.000.
- Verificador iter 5 · README «Resultados», frases del jurado, cifras F14–F18.

## Tomadas iter 4 (03:08)
- H08/H09/H10 · EN PRUEBA · Explorador A · criterio: cinco motivos binarios por registro (v2): M1 cierres gemelos = dos grupos de 1 cuerda con el mismo valor > 0, separados por ≤ 3 grupos; M2 = M1 con al menos una cuerda de color mezclado; M3 subsidiaria pequeña (≤ 20 % del padre) en cada miembro de un par igual contiguo; M4 serie de ≥ 3 cuerdas contiguas del mismo color dentro de un grupo; M5 alternancia a-b-a-b (a ≠ b). Nulo: 500 mezclas por registro (prevalencia real vs mezclada, p global por motivo). Específico de Huánuco si la co-ocurrencia de motivos (M1+M3+M5) en un registro supera a las mezclas con p < 0,05 global. Se corrige por 5 pruebas (Bonferroni 0,01).
- H27 + H05 · EN PRUEBA · Explorador B · criterio H27: concatenar KH0479–KH0482 en el orden de sus números de museo/cuerda (declarar el orden antes) y puntuar como un registro; H05: en el top 6 de robustez, contar cuerdas de la ventana con nudos dudosos (accepted_knot / invalid_contribution / nudos largos de 1 vuelta / ochos) y recalcular sin ellas.
- Escéptico iter 4 · H28 (2.000 mezclas + p_esp con permutaciones y Dirichlet) en el top 6 de robustez + H31.
- Etnohistoriador iter 4 · KH0494, KH0131, KH0408, KH0321, KH0507; Incahuasi.

## Tomadas iter 3 (02:08)
- H30 · EN PRUEBA · Explorador A · criterio: conjunto administrativo A = Puruchuco/Huaquerones (KH0297–KH0319, KH0404), Incahuasi (KH0491–KH0519, KH0608–KH0630), Santa (KH0323–KH0328). Se compara con el resto R: (i) proporción de evaluables con p < 0,05, (ii) puntaje medio de los evaluables, (iii) p_esp. Prueba exacta de Fisher para (i) y permutación de etiquetas (10.000) para (ii). La firma «captura el género» si A supera a R con p < 0,05 en (i) o (ii).
- H06 · EN PRUEBA · Explorador B · criterio: re-agrupar registros con < 6 grupos cortando donde el espaciado medido entre colgantes consecutivas (Large: ATTACH_POS) supera la mediana del registro + 1 cm, o donde cambia la familia de color dominante; regla fija antes de ver resultados. Con los nuevos grupos, misma firma y mismo p condicional (500 mezclas). Se reporta cuántos registros se rescatan y si alguno entra al top 10 validado (como sensibilidad, no reemplaza a v2 sin Escéptico).
- Escéptico iter 3 · ataques sobre v2 + p_esp con las 179 permutaciones + ranking por robustez.
- Verificador iter 3 · H22 y documentos v2.

## Tomadas iter 2 (01:08)
- H23 · EN PRUEBA · Explorador A · criterio: por registro, p_esp = (1 + #controles con puntaje ≥ Huánuco) / (1 + N), con N = 200 controles: 100 de sumas permutadas y 100 de sumas sorteadas (Dirichlet sobre 6 grupos, total 3880). Huánuco es específico en un registro si p_esp < 0,05. Se corre con y sin cuerdas no colgantes. Global: ¿cuántos registros con p_esp < 0,05 frente a lo esperado (5 %)?
- H07 + H29 · EN PRUEBA · Explorador B · criterio H07: una cuerda (colgante o superior) del registro cuyo valor iguala (±2 %) la suma de un bloque del modelo en la ventana (estatal = g1+g2+g6, local = g3+g4+g7, total), excluyendo las cuerdas del propio bloque. Nulo: mezclas dentro del registro (200). H29: cuántos evaluados tienen grupo 0 y si cambian al agrupar solo > 0.
- Escéptico iter 2 · versión sin no colgantes (F2) + H24 sentido de lectura.
- Etnohistoriador iter 2 · cronología y región de los candidatos.

## Historial de tomadas
- H01 · EN PRUEBA · iter 1 · 00:00 · criterio: dos registros son duplicados si comparten ≥80 % de la secuencia de valores de nivel 1 alineada (o igual museo y número); par/hermano si comparten procedencia y museo y un tramo ≥10 cuerdas idéntico. Nulo: pares aleatorios de registros del mismo tamaño.
- H02 · EN PRUEBA · iter 1 · 00:00 · criterio: excluir del nivel 1 las cuerdas con okr_classification T, TPA, M, K, PA, X, A–F y recalcular firma y mezclas; el top 5 se mantiene si ≥4 de 5 siguen con p < 0,05 y en el top 10.
- Escéptico iter 1: top 5 de la línea base (H03 orden invertido, H16 grilla de pesos, H17 nulo por grupos).

## Cerradas
- H01 · RECHAZADO · iter 1 (F1)
- H23 · DÉBIL · iter 2 (F5)
- H07 · RECHAZADO · iter 2 (F6)
- H29 · CONFIRMADO sin efecto, incorporado · iter 2 (F7)
- H02 · CONFIRMADO, incorporado · iter 2 (F8)
- H24 · decidido: orden registrado · iter 2 (F8)
- Fallo de la mezcla · CONFIRMADO, incorporado · iter 2 (F8)
- H30 · RECHAZADO · iter 3 (F11)
- H06 · RECHAZADO (sin medida) · iter 3 (F12)
- H22 · CONFIRMADO · iter 3 (F13)
- Ranking por robustez · iter 3 (F14)
- H08/H09/H10 · RECHAZADO (M3, M5 débiles) · iter 4 (F15)
- H27 · CONFIRMADO mantiene · iter 4 (F16)
- H05 · CONFIRMADO · iter 4 (F16)
- H28 · finalistas KH0494 y KH0008 · iter 4 (F18)
- H31 · RECHAZADO · iter 4 (F18)
- H32 · CONFIRMADO rasgo del cordón (Incahuasi) · iter 5 (F19)
- H13 · KH0008 DÉBIL; observador RECHAZADO · iter 5 (F20)
- H33 · M3 RECHAZADO, M5 sobrevive · iter 5 (F21)
- Matriz y fichas · iter 6 (F23, F24)
- H34 · CONFIRMADO: la especificidad depende del color · iter 6 (F25), precisado en F28
- Pistas sin color · DÉBIL · iter 7 (F29)
- Colores «ilustrativos» · corregido · iter 7 (F27)
- H02 · PROPUESTO fuerte · iter 1 (F2), pasa a la iter 2
- H03, H16, H17, H18, H19 · probadas por el Escéptico iter 1 (F3) sobre la línea base
- Verificación iter 1 (F4)

## Cambios a la solución
(ninguno)
