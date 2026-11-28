> **Superado por `pitch_v3.md`** (aplica F27–F29). Se conserva como historial.

# Pitch v2 · Escéptico iter 7

Objetivo de esta versión: que el jurado no pueda atacar el pitch por sobreafirmar. Parte de `loop/pitch_borrador.md` y lo actualiza con F23 (matriz de 8 ataques), F24 (fichas y comparación 5.º/6.º) y F25 (variante sin color).

Fuentes: `loop/FINDINGS.md` F0–F26, `results/matriz_robustez.md`, `results/fichas/*.md` (incluida `comparacion_5_6.md`), `README.md`, `loop/verificacion_iter5.md`, `loop/etnohistoria_iter4.md` (con sus correcciones al final) y el texto de las bases (§13 criterios, §19 resultado esperado, «Qué puedes construir»). Los corchetes dicen de dónde sale cada cifra: [F23] = FINDINGS F23; [bases] = texto oficial; [README]; [matriz] = `results/matriz_robustez.md`; [5v6] = `results/fichas/comparacion_5_6.md`. **Quitar los corchetes y las indicaciones de pantalla antes de presentar.**

## Dos avisos antes de ensayar

1. **Los colores de QU1001 no son «ilustrativos» según la ficha.** Las bases marcan como ilustrativo solo el **espaciado** («El espaciado de 2 a 6 cm es ilustrativo»; `model_group_spacing … illustrative`). De los colores dicen que la reproducción «conserva los valores y códigos de color Ascher». F20, F25, el README y el visor dicen «los colores de QU1001 son ilustrativos según la propia ficha»: eso **no está en las bases**. Lo que sí es cierto, porque QU1001 es una reconstrucción moderna sin objeto (no tiene código KH): sus colores no vienen de un quipu observado, vienen de la reconstrucción. El guion usa solo esa frase. Corregir README, visor y F20/F25 antes del domingo (no lo edito aquí: esta tarea solo escribe este archivo).
2. **El visor está desactualizado.** `viewer/data.json` (07:14) es anterior a la corrección de F25 y al cambio de `run.py` que mete la matriz: la tarjeta «Coincidencias con el umbral del 5.º puesto» muestra **5 reales, p 0,31** (el error que F25 corrigió; lo correcto es 9 frente a 3,8, p 0,004) y la tarjeta «Matriz de ataques» **no aparece** (`data.json` no tiene la clave `matriz`). Antes de presentar: `python3 run.py --data data/open-quipu --reps 500` y comprobar en la pestaña «Validación» que salen 9 reales y la matriz.

---

## 1. Guion (unas 750 palabras sin corchetes ni indicaciones de pantalla)

### (a) El modelo · ~0:00–0:45

> **Pantalla: visor, pestaña «Quipus», `#QU1001`, con «Grupos del modelo» activado.**

En 1549, en la visita de Juan de Mori y Hernando Alonso Malpartida a Huánuco, un escribano anotó lo que los khipukamayuq leían en sus quipus: los servicios que daban al Inca [F13]. Alejo Rojas lo reconstruyó como la ficha QU1001: servicios estatales, ochocientos más setecientos más quinientos, dos mil; servicios locales, ochocientos más quinientos ochenta más quinientos, mil ochocientos ochenta [README] [bases]. Las bases advierten que no es simétrica y piden no forzar los datos [bases].

La tomamos como lo que es: una reconstrucción moderna. Algunas cifras son elecciones del autor, como la plata o la sal [F13]; el espaciado es ilustrativo [bases]; y los colores no vienen de un quipu observado, sino de la reconstrucción [bases]. Ese detalle va a importar.

### (b) El método · ~0:45–1:25

Recorrimos el corpus oficial Open Quipu, edición Medium, seiscientas fichas, sin datos de fuera [README]. Fijamos la regla antes de mirar: una firma de dos bloques sobre los grupos registrados, en su orden, que compara proporciones, patrones y relaciones de color, sin suponer que un color es un servicio [README]. Un vacío no es un cero: un bloque incompleto no se evalúa [README]. Y quitamos mil veintiocho cuerdas no colgantes, que repetían la suma del grupo vecino e inflaban el puntaje [F2] [F8]. Quedan ciento tres registros evaluables de quinientos ochenta y cuatro [F10].

### (c) Nivel 2: cinco en orden, cuatro condicionales · ~1:25–3:05

> **Pantalla: pestaña «Validación», tarjeta «Matriz de ataques».** Después `#KH0494` con «Huánuco debajo» (cuerdas de la ventana y faltantes).

Esta es nuestra pantalla de evidencia: ocho ataques por candidato, entre ellos sus propias mezclas, comparaciones múltiples, especificidad frente a las mismas sumas en otro orden, leerlo al revés, color grueso y otros pesos [F23]. Ninguno supera los ocho; los mejores llegan a seis [F23]. Por eso damos cinco en orden, no un top cerrado: los cuatro primeros son candidatos condicionales, cada uno con su punto débil.

**KH0494**, excavado en Incahuasi, un centro de almacenaje inca [F17]. Supera dos mil mezclas, q 0,034, y a casi todos los órdenes alternativos de sus sumas, p 0,033 [F18] [F23]. Punto débil: depende del color fino; con familias de color gruesas deja de validar, p 0,28 [F20] [F23].

**KH0008**, sin procedencia [F9]. Específico, p 0,017 [F18]; pero leído al revés no valida, p 0,99, y con color grueso cae a 0,45 [F23].

**KH0480**, de Pachacamac, parte del objeto de Berlín VA 42607, contado una sola vez [F9] [F16]. Resiste el color grueso y los grupos enteros [F23]; su especificidad queda en 0,050, justo en el límite, y solo 577 de dos mil mezclas se pudieron puntuar [F23].

**KH0131**, de un lote rotulado «Ica»: resiste el color grueso [F23], pero tiene once colgantes y especificidad en el límite [F23].

> **Pantalla: filas 5 y 6 de la matriz.**

Las bases piden comparar el quinto y el sexto [bases]. Quinto, KH0408; sexto, KH0321 [F14]. Por puntaje, el orden se invertiría: 0,641 frente a 0,638 [5v6]. Lo cambia la evidencia: KH0408 resiste mover grupos enteros, p 0,012, y KH0321 no, p 0,21; KH0408 resiste el color grueso y KH0321 no [F23]; y KH0408 coincide en cinco de seis proporciones, KH0321 en tres [F24]. Pero ninguno es propio de Huánuco: especificidad 0,29 y 0,69 [F23]. Son estructuras regulares, no del género.

### (d) Nivel 3: no es azar, no es Huánuco, y depende del color · ~3:05–4:20

> **Pantalla: «¿Es casualidad?»: histograma del umbral del 5.º puesto y control negativo.**

No es azar: con el umbral del quinto puesto hay nueve coincidencias reales frente a 3,8 en las mezclas, p 0,004 [F25]; con un umbral fijo de 0,60, cuarenta frente a 25,8, p 0,002 [F13]. Con dos mil mezclas, seis registros pasan Benjamini-Hochberg con q menor que 0,1 [F23].

Pero no es Huánuco: veinte modelos falsos, las mismas sumas en otro orden, dan un exceso parecido; Huánuco queda duodécimo de veintiuno [F10] [F13]. Y los quipus administrativos conocidos, Puruchuco, Incahuasi y Santa, no puntúan más que el resto, p 0,60 [F11].

Y lo más nuevo: la poca especificidad que queda depende del color. Sin color en la firma, KH0494 sigue superando a sus mezclas pero deja de ser específico, p 0,14; KH0008 pierde sus mezclas; KH0480 pierde ambas cosas [F25]. Solo KH0131 se sostiene, y con especificidad en el límite [F25]. Y los colores del modelo vienen de la reconstrucción: es la parte menos documentada.

Conclusión: la firma mide una regularidad general de los quipus. Según Urton y Chu, Incahuasi contaba bienes de almacén, no turnos de trabajo [F17]: KH0494 es una coincidencia de estructura numérica, no un registro de mit'a.

### (e) Límites y siguiente paso · ~4:20–5:00

Doscientos setenta y siete registros tienen menos de seis grupos y no se evalúan sin inventar posiciones [F12]. Faltan en el corpus los quipus de Incahuasi KH0608 a KH0630 [F11] [F18].

Lo resolverían colores documentados, posiciones medidas y esos quipus. La regla ya es reproducible: con esos datos diría si queda algo propio de Huánuco.

> **Cierre en pantalla:** la matriz de ataques.

---

## 2. Mensaje central (para repetir)

Mostramos cinco quipus en orden cuya estructura numérica supera al azar, y los presentamos como candidatos condicionales con su punto débil a la vista, porque ninguno resiste los ocho ataques. La regularidad que capta la firma es real pero general de los quipus: modelos falsos con las mismas sumas en otro orden la reproducen, y la poca especificidad de Huánuco que queda depende del color, que en QU1001 sale de la reconstrucción y no de un quipu observado. El avance verificable es saber qué basta y qué no basta para atribuir un quipu al género de Huánuco, y qué datos lo decidirían.

---

## 3. Preguntas probables del jurado (10)

**1. «¿Y si los colores son ilustrativos?»**
Primero una precisión: la ficha marca como ilustrativo el espaciado; de los colores dice que conserva los códigos Ascher de la reconstrucción [bases]. En cualquier caso no vienen de un quipu observado, así que no nos apoyamos en ellos sin probar qué pasa sin ellos. Lo probamos de dos maneras. Con familias gruesas (claro, oscuro, color), KH0494 y KH0008 dejan de validar (0,278 y 0,453) y KH0480, KH0131 y KH0408 se mantienen [F20] [F23]. Sin color en la firma, KH0494 sigue superando a sus mezclas pero deja de ser específico (p_esp 0,139), KH0008 pierde sus mezclas (0,535), KH0480 pierde ambas, y KH0131 resiste (p 0,0005) con especificidad en el límite (0,050) [F25]. El único que supera sus mezclas y es específico sin color es KH0507, y no pasa la corrección por comparaciones múltiples (q 0,24 / 0,14) [F25]. Aparecen validados nuevos sin color; entre ellos solo KH0164 y KH0104 son específicos, y no los hemos pasado por la matriz [F25]. Respuesta corta: si se deja fuera el color, la respuesta de nivel 2 se debilita, y por eso lo decimos en el pitch.

**2. «¿Por qué no presentan un top 5 cerrado?»**
Sí presentamos cinco, en orden: KH0494, KH0008, KH0480, KH0131 y KH0408 [F14]. Lo que no hacemos es darles la misma confianza, porque ninguno supera los ocho ataques y cada uno falla uno distinto [F23]. Un top 5 por puntaje sería frágil: el de la primera corrida incluía a KH0358, que después cayó [F14], y KH0494 queda en el top 5 en 0 de 16 combinaciones de pesos, aunque en el top 10 en el 94 % [matriz]. Por eso el orden sale de los ataques, no del puntaje, y KH0408, el quinto, se presenta como estructura regular sin especificidad (p_esp 0,289) [F23].

**3. «¿KH0494 registra impuestos como los de Incahuasi?»**
No lo afirmamos. Urton y Chu 2019 proponen que algunos quipus de Incahuasi registran un impuesto sobre los depósitos, con un esquema de número grande, un valor fijo como 208 y otros valores que con el 208 dan el número grande [F17] [etnohistoria_iter4, correcciones]. «Primera evidencia de un impuesto» es el titular de Science News, con un «may», no una afirmación de los autores [etnohistoria_iter4, correcciones]. Nuestro método no busca ese esquema y no lo probamos en KH0494. Lo que sí sabemos: es de excavación, de la pila de quipus del corredor (Sector C), Horizonte Tardío por contexto [F17], y de su lote solo él valida [F19]. Coincide en estructura numérica con el modelo; de su contenido no decimos nada.

**4. «¿Entonces no encontraron nada?»**
Encontramos dos cosas verificables. Hay más coincidencias que en las mezclas (9 frente a 3,8, p 0,004 [F25]; 40 frente a 25,8, p 0,002 [F13]) y seis registros pasan Benjamini-Hochberg a 2.000 mezclas [F23]. Y mostramos que esa estructura también aparece con modelos falsos [F10] [F13] y que la especificidad depende del color [F25]. Para un arqueólogo, saber que esta firma no basta para atribuir un quipu al género evita atribuciones falsas.

**5. «¿Por qué confiar en sus pesos?»**
No pedimos confiar: son una decisión del equipo y lo decimos [README]. Reportamos estructura, patrones y color por separado, y probamos 16 combinaciones de pesos como ataque [F3] [matriz]. De los cinco, solo KH0008 y KH0480 quedan en el top 5 en al menos la mitad de ellas (75 % y 56 %) [matriz]. Además corrimos la firma sin color [F25].

**6. «¿Por qué excluyen las cuerdas superiores?»**
La guía de Open Quipu las dibuja hacia arriba; no son colgantes [README]. En los primeros candidatos repetían la suma del grupo vecino y formaban grupos falsos de una cuerda: KH0359 y KH0007 caían a p 0,21 y 0,24 sin ellas [F2]. Ninguna cuerda superior iguala un bloque estatal, local ni el total [F2]. Es una corrección de lectura del dato, no un ajuste a favor: bajó el número de validados [F2] [F8].

**7. «¿Qué pasa si un vacío es cero?»**
Estaríamos inventando una suma; las bases lo prohíben [bases]. Una ventana con un grupo incompleto no se evalúa, y una mezcla que deja un vacío no cuenta; con menos de 20 mezclas evaluables no damos p [README]. Esa corrección quitó validados falsos: de 33, 25 tenían menos de la mitad de las mezclas evaluables [F8]. Por eso marcamos que KH0480 tiene solo 577 de 2.000 mezclas evaluables [matriz].

**8. «¿Qué evidencia cambió el orden entre el 5.º y el 6.º?»**
Por puntaje, KH0321 iría delante (0,641 frente a 0,638) [5v6]. En los seis ataques de F14 empataban a 4 y desempató la especificidad (0,289 frente a 0,689) [5v6]. En la matriz de ocho, KH0408 pasa 6 y KH0321 4: KH0408 resiste mover grupos enteros (0,012 frente a 0,213) y el color grueso (0,0005 frente a 0,097) [F23]. Leído al revés, KH0408 es un empate: 0,0499 con esta semilla y 0,076 con otra [matriz]. Ninguno de los dos es propio de Huánuco.

**9. «¿No cuentan dos veces el mismo quipu?»**
En el top no hay duplicados [F1]. Las cuatro fichas del objeto de Berlín VA 42607 cuentan como un candidato, y leer el objeto completo no cambia KH0480 [F9] [F16]. Tampoco hay efecto del registrador en el color (Kruskal-Wallis p 0,57) [F20].

**10. «¿Usaron IA?»**
Sí, y está declarado en el README como piden las bases: Claude Code ayudó a buscar literatura, leer las bases y escribir el código del buscador, del ranking y del visor [README]. El equipo fijó la regla antes de recorrer el corpus, revisó resultados y textos, y puede explicar cada módulo [README]. Cada afirmación pasó por verificación contra los resultados [F4] [F13] [F22].

---

## 4. Checklist «antes de presentar»

Estado = cómo queda la afirmación del guion frente a su hallazgo. CONFIRMADO: el hallazgo la sostiene (si el hallazgo «rechaza» una hipótesis, la afirmación es justamente ese rechazo). DÉBIL: la cifra se reproduce pero el hallazgo no tiene línea de estado, o la afirmación necesita matiz. RECHAZADO: no se puede decir. ⚠ = revisar antes de presentar.

| # | Afirmación del guion | Fuente | Estado del hallazgo en FINDINGS | Estado de la afirmación | ⚠ |
|---|---|---|---|---|---|
| 1 | Visita de 1549, Mori y Malpartida | F13 | CONFIRMADO | CONFIRMADO | |
| 2 | QU1001: 800 + 700 + 500 = 2.000; 800 + 580 + 500 = 1.880 | README, bases | (texto oficial) | CONFIRMADO | |
| 3 | Las bases: no es simétrica, no forzar los datos | bases | (texto oficial) | CONFIRMADO | |
| 4 | Plata y sal son elecciones del autor | F13 | CONFIRMADO | CONFIRMADO | |
| 5 | El espaciado es ilustrativo | bases | (texto oficial) | CONFIRMADO | |
| 6 | Los colores no vienen de un quipu observado, sino de la reconstrucción | bases (reconstrucción sin KH) | F20/F25 dicen «ilustrativos según la ficha» | CONFIRMADO con esta redacción; «ilustrativos según la ficha» es RECHAZADO | ⚠ no decir «la ficha dice que los colores son ilustrativos»; corregir README, visor, F20, F25 |
| 7 | 600 fichas, corpus oficial, sin datos de fuera | README | verif. 5 n.º 32 VERIFICADO | CONFIRMADO | |
| 8 | Regla fijada antes; vacío no es cero | README, F8 | F8 CONFIRMADO | CONFIRMADO | |
| 9 | 1.028 cuerdas no colgantes excluidas; inflaban el puntaje | F2, F8 | F2 PROPUESTO → F8 CONFIRMADO | CONFIRMADO | |
| 10 | 103 evaluables de 584 | F10 | F10 sin estado; verif. 5 n.º 1 VERIFICADO | CONFIRMADO | |
| 11 | Ocho ataques; ninguno los supera; los mejores 6 de 8 | F23, matriz | F23 sin línea de estado (entregable reproducible) | DÉBIL formal | ⚠ añadir «Estado: CONFIRMADO» a F23 o repetir la corrida |
| 12 | KH0494: p 0,0015, q 0,034, p_esp 0,033 | F18, F23 | F18 sin estado; verif. 5 n.º 6 VERIFICADO; F14 CONFIRMADO 6/6 | CONFIRMADO (candidato condicional) | |
| 13 | KH0494 de Incahuasi, centro de almacenaje | F17 | sin estado; verif. 5 n.º 31 VERIFICADO | CONFIRMADO | |
| 14 | KH0494 con color grueso: p 0,28 | F20, F23 | F20: «KH0494 condicionado al color fino» | CONFIRMADO | |
| 15 | KH0008: p_esp 0,017; al revés 0,99; color grueso 0,45 | F18, F23, F20 | F20: KH0008 **DÉBIL como finalista** | CONFIRMADO como cifra; el candidato es DÉBIL | ⚠ presentarlo siempre con su punto débil, nunca como «específico» a secas |
| 16 | KH0480 es parte de VA 42607, contado una vez | F9, F16 | F16 CONFIRMADO | CONFIRMADO | |
| 17 | KH0480 resiste color grueso y grupos enteros; p_esp 0,050; 577 de 2.000 | F23 | F23 sin estado | CONFIRMADO como cifra; p_esp 0,050 **no** es < 0,05 | ⚠ decir «en el límite», nunca «específico» (F22) |
| 18 | KH0131: once colgantes, especificidad en el límite | F23, F14 | F14 CONFIRMADO 4/6 «diminuto» | CONFIRMADO | |
| 19 | 5.º KH0408, 6.º KH0321 | F14 | CONFIRMADO | CONFIRMADO | |
| 20 | Por puntaje se invertiría: 0,641 frente a 0,638 | 5v6, matriz | F24 sin estado | CONFIRMADO | |
| 21 | Grupos enteros 0,012 frente a 0,21; color grueso KH0408 sí, KH0321 no | F23 | F23 sin estado; F14 dio 0,016 / 0,186 (mismo lado de 0,05) | CONFIRMADO | |
| 22 | Cinco de seis proporciones frente a tres | F24 | sin estado (sale de las fichas) | CONFIRMADO | |
| 23 | Especificidad 0,29 y 0,69 | F23, F18 | F18: «no son propios de Huánuco» | CONFIRMADO | |
| 24 | Umbral del 5.º: 9 reales frente a 3,8, p 0,004 | F25 | CONFIRMADO | CONFIRMADO | ⚠ el visor aún muestra 5 y p 0,31: regenerar `data.json` |
| 25 | Umbral fijo 0,60: 40 frente a 25,8, p 0,002 | F13 | CONFIRMADO | CONFIRMADO | |
| 26 | Seis registros con q < 0,1 a 2.000 mezclas | F23 | sin estado; README ya lo recoge | CONFIRMADO como cifra | ⚠ el visor dice «q < 0,1: 3» (corrida a 500): decirlo si el jurado mira la pantalla |
| 27 | 20 modelos falsos dan exceso parecido; Huánuco 12.º de 21 | F10, F13, F0 | F0 y F13 CONFIRMADO; verif. 5 n.º 3 | CONFIRMADO | |
| 28 | Los administrativos no puntúan más, p 0,60 | F11 | hipótesis «la firma captura el género» RECHAZADA | CONFIRMADO (es el rechazo) | |
| 29 | Sin color: KH0494 p_esp 0,14; KH0008 pierde mezclas; KH0480 pierde ambas; KH0131 se sostiene en el límite | F25 | CONFIRMADO | CONFIRMADO | |
| 30 | La especificidad descansa en la parte menos documentada del modelo | F25 + aviso 1 | interpretación | DÉBIL (interpretación razonable, no medida) | ⚠ decirlo como lectura, no como resultado |
| 31 | Incahuasi contaba bienes de almacén, no turnos | F17 | verif. 5 n.º 31 VERIFICADO | CONFIRMADO | |
| 32 | 277 registros con menos de 6 grupos; punto de unión sin medir | F12 | hipótesis RECHAZADA = límite CONFIRMADO | CONFIRMADO | |
| 33 | Faltan KH0608–KH0630 | F11, F18 | CONFIRMADO (H31 RECHAZADO, anotado como límite) | CONFIRMADO | |

**Ninguna afirmación del guion es RECHAZADO.** Las marcadas ⚠ son de forma (hallazgo sin línea de estado), de matiz (KH0008, KH0480, n.º 30) o de pantalla (visor desactualizado). La única afirmación del material de apoyo que es RECHAZADO es «los colores de QU1001 son ilustrativos según la ficha» (n.º 6): está en F20, F25, el README y el visor, no en el guion.

### Qué se quitó o cambió del borrador y por qué

| Del borrador | Problema | Ahora |
|---|---|---|
| «seis ataques… Ninguno los resiste todos» | Falso con esos seis: KH0494 pasó 6/6 en F14 | «ocho ataques; ninguno los supera; los mejores 6 de 8» [F23] |
| «sus colores y espaciados son ilustrativos [F13] [README]» | F13 no lo dice; las bases solo marcan el espaciado | «el espaciado es ilustrativo; los colores vienen de la reconstrucción» [bases] |
| «los motivos propios… no aparecen juntos en ningún registro [F15]» | Tampoco en las mezclas (0,04 esperados): no informa ni a favor ni en contra (verif. 5 n.º 7) | eliminado |
| «los candidatos pasan la corrección de Benjamini-Hochberg [F18]» | F18 solo da q para KH0494 y KH0008 | «seis registros con q < 0,1 a 2.000 mezclas» [F23] |
| KH0480 «resiste el color grueso y la mezcla por grupos» como fortaleza sin más | Sin color pierde mezclas y especificidad [F25]; solo 577 mezclas evaluables | se dice su punto débil y se menciona en el nivel 3 |
| KH0008 «también específico» | DÉBIL como finalista [F20]; al revés 0,99 y sin color 0,535 | se presenta con ambos fallos |
| Preguntas «registrador» y «¿el modelo es fiable?» | Sin hueco para las tres preguntas nuevas | registrador va en la 9; el modelo, en el guion (a) y en la 1 |

---

## 5. Diapositivas (7)

1. **Título y pregunta.** «Buscador de Huánuco». Pregunta principal: nivel 2 (cinco quipus que mejor representan el género), con evidencia de nivel 3 [bases]. El mensaje central en una línea: «Cinco en orden, ninguno a prueba de todo; la regularidad es de los quipus, y la especificidad depende del color».
2. **El modelo.** Visor, pestaña «Quipus», `#QU1001` con «Grupos del modelo». Al lado, la tabla de `results/fichas/QU1001.md` reducida a grupo · categoría · suma (2.000 / 1.880). Tres notas al pie: elecciones del autor (plata 60, oro 120, sal 40) [F13]; espaciado ilustrativo [bases]; colores de la reconstrucción, no observados.
3. **La regla.** Tabla de componentes del README (estructura 0,50 · patrones 0,25 · color 0,25). Embudo: 600 fichas → 584 registros KH → 103 evaluables [F10]. Tres reglas de cuidado: vacío no es cero; sin cuerdas no colgantes (1.028) [F2]; p solo con ≥ 20 mezclas evaluables [F8].
4. **Pantalla de evidencia: la matriz.** Visor, «Validación», tarjeta «Matriz de ataques» (= `results/matriz_robustez.md`, filas 1–6). Resaltar la columna «Punto débil» de los cuatro condicionales. Luego `#KH0494` con «Huánuco debajo»: tabla de su ficha (grupo, cuerdas, suma, proporción, coincide), 4 de 6 categorías [F24].
5. **5.º frente a 6.º.** Tabla «Los seis ataques» y tabla de proporciones de `results/fichas/comparacion_5_6.md`, más las filas 5 y 6 de la matriz (6/8 frente a 4/8). Título: «El puntaje los invertía; los grupos enteros y el color grueso los ordenan; ninguno es Huánuco».
6. **Nivel 3.** Visor, «¿Es casualidad?»: histograma del umbral del 5.º puesto (9 frente a 3,8, p 0,004) [F25] y gráfico del control negativo (Huánuco 12.º de 21) [F10]. Debajo, tabla pequeña «con color / sin color» de p_esp: KH0494 0,033 → 0,139; KH0008 0,017 → pierde mezclas (p 0,535); KH0480 0,050 → pierde ambas; KH0131 0,050 → 0,050 [F18] [F25].
7. **Límites y siguiente paso.** 277 registros sin evaluar (punto de unión sin medir) [F12]; KH0608–KH0630 fuera del corpus [F11]; colores del modelo sin documentar. Qué lo resolvería: colores documentados, posiciones medidas, los quipus que faltan. Cerrar con la matriz en pantalla.
