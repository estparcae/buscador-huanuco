# Borrador del pitch · Etnohistoriador iter 6

Jurado académico (arqueología, etnohistoria). Criterios: coherencia etnohistórica 25, solución computacional 25, resultados 35, validación/documentación/presentación 15 (bases §13). Pitch de 5 minutos y 3 de preguntas.

Fuentes de este borrador: `README.md`, `loop/FINDINGS.md` (F0–F22 y la síntesis tras la iter 5), `loop/etnohistoria_iter2.md`, `loop/etnohistoria_iter4.md` (con sus correcciones), `loop/verificacion_iter3.md`, `loop/verificacion_iter5.md`, `loop/robustez_iter3.md` y el texto de las bases. Los corchetes indican de dónde sale cada cifra: [F18] = FINDINGS F18; [README] = README; [bases] = texto oficial; [robustez] = `loop/robustez_iter3.md`. **Quitar los corchetes antes de presentar.**

---

## 1. Guion (unas 745 palabras sin corchetes ni indicaciones de pantalla)

### (a) El modelo y por qué importa · ~0:00–0:50

> **Pantalla: visor, pestaña «Quipus», abrir `#QU1001`** (el modelo en rojo oscuro, «Grupos del modelo» activado).

En 1549, durante la visita de Juan de Mori y Hernando Alonso Malpartida a los chupaychu de Huánuco, un escribano anotó lo que los khipukamayuq leían en sus quipus: los servicios que daban al Inca [F13]. Marie Helmer publicó ese testimonio en los *Travaux* del IFEA [F13]. Alejo Rojas lo reconstruyó como un quipu, la ficha QU1001, con dos bloques: servicios estatales, ochocientos más setecientos, más quinientos, dos mil; y servicios locales, ochocientos más quinientos ochenta, más quinientos, mil ochocientos ochenta [README] [bases].

La hipótesis esperaba dos bloques de dos mil, y la propia organización lo advierte: la ficha no es simétrica, y pide no forzar los datos [bases]. La tomamos tal cual, sabiendo que es una reconstrucción moderna: algunas cifras son elecciones del autor, como la plata o la sal, y sus colores y espaciados son ilustrativos [F13] [README].

Importa porque es un raro caso en que un documento dice qué contaba un quipu.

### (b) El método, de un tirón · ~0:50–1:35

Recorrimos el corpus oficial Open Quipu, edición Medium, seiscientas fichas [README], sin datos de fuera. Definimos la regla antes de mirar: una firma de dos bloques sobre los grupos que registró el investigador, en su orden, que compara proporciones de las sumas, patrones y relaciones de color, sin suponer que un color es un servicio [README]. Dos reglas de cuidado: un valor vacío no es un cero, así que un bloque incompleto no se evalúa [README]; y dejamos fuera las cuerdas que no son colgantes, mil veintiocho [F2], porque las cuerdas superiores repetían la suma del grupo vecino e inflaban el puntaje [F2].

### (c) Nivel 2: cuatro candidatos condicionales · ~1:35–3:00

> **Pantalla: `#KH0494`, con «Huánuco debajo» activado.** Señalar las cuerdas de la ventana y las grises (datos faltantes). Luego `#KH0008`, `#KH0480`, `#KH0131`, unos segundos cada uno.

Solo ciento tres registros tienen bloques completos para evaluar [F10]. A los que superaron a sus propias mezclas les aplicamos seis ataques: orden invertido, otros pesos, mezcla por grupos, tamaño, semillas y especificidad [F14]. Ninguno los resiste todos [síntesis]. Por eso no presentamos un top cerrado, sino cuatro candidatos condicionales, cada uno con su punto débil:

**KH0494**, excavado en Incahuasi, un centro de almacenaje inca [F17]. Supera a dos mil mezclas, con q de 0,034 [F18], y supera a casi todas las otras órdenes posibles de las mismas sumas (p 0,033) [F18]. Su debilidad: depende del color fino [F20] y queda al límite con la mezcla por grupos, 0,046 [F21].

**KH0008**, del Museo del Indio Americano, sin procedencia [F9]. También específico (p 0,017) [F18]; pero lo distingue solo el color, y con familias de color gruesas cae a 0,45 [F20].

**KH0480**, de Pachacamac, parte del objeto de Berlín VA 42607, que contamos una sola vez [F9] [F16]. Resiste el color grueso y la mezcla por grupos [F20] [F21]; su especificidad queda en el límite, 0,050 [F14].

**KH0131**, de un lote rotulado «Ica»: resiste el color grueso [F20], pero tiene solo once colgantes [F14] y especificidad en el límite [F18].

El quinto del ranking por robustez, KH0408, supera a sus mezclas pero no es propio de Huánuco (p 0,289) [F18].

### (d) Nivel 3: no es azar, pero no es Huánuco · ~3:00–4:15

> **Pantalla: pestaña «Validación»** («¿Es casualidad?»: coincidencias reales frente a mezcladas, y el gráfico del control negativo).

Este es nuestro hallazgo principal, y lo decimos tal cual.

Primero: no es azar. Con un umbral fijo hay cuarenta coincidencias reales frente a veinticinco coma ocho en las mezclas, p 0,002 [F13]; y los candidatos pasan la corrección por comparaciones múltiples de Benjamini-Hochberg [F18].

Segundo: no es específico de Huánuco. Corrimos el mismo método con veinte modelos falsos, las mismas sumas en otro orden, y dan un exceso parecido [F0] [F13]; Huánuco queda duodécimo de veintiuno [F10]. Los quipus administrativos conocidos, Puruchuco, Incahuasi y Santa, no puntúan más que el resto (p 0,60) [F11]: el control positivo falla. Y los motivos propios del modelo, cierres gemelos, subsidiarias pequeñas en par, alternancia, no aparecen juntos en ningún registro [F15].

Conclusión: lo que mide la firma es una regularidad general de los quipus, no una huella de Huánuco. Con KH0494 lo leemos así: Urton y Chu muestran que Incahuasi contaba bienes de almacén, no turnos de trabajo [F17]; es una coincidencia de estructura numérica, no un registro de mit'a.

### (e) Límites y siguientes pasos · ~4:15–5:00

Doscientos setenta y siete registros tienen menos de seis grupos y no se pueden evaluar sin inventar posiciones: el punto de unión no se midió [F12]. Los colores del modelo son ilustrativos, y dos candidatos dependen del color [F20]. Faltan en el corpus los quipus de Incahuasi KH0608 a KH0630, así que no podemos saber si el patrón es del archivo [F18].

¿Qué lo resolvería? Posiciones de unión medidas, los quipus de Incahuasi que faltan, fechados directos y un modelo con colores observados. Con eso, la misma regla, que ya es reproducible, diría si queda algo propio de Huánuco.

> **Cierre en pantalla:** matriz de ataques de los cuatro candidatos (de `robustez_iter3.md` + F20 + F21).

---

## 2. Preguntas probables del jurado

**1. «¿Entonces no encontraron nada?»**
Encontramos dos cosas verificables. Hay candidatos que superan a sus mezclas con corrección por comparaciones múltiples (KH0494 y KH0008, q 0,034 [F18]). Y mostramos que la estructura que capta la firma también aparece con modelos falsos [F13], así que el exceso es general de los quipus y no de Huánuco. Para un arqueólogo, saber que esta firma no basta para identificar el género es un resultado útil: evita atribuciones falsas.

**2. «¿Por qué confiar en sus pesos?»**
No pedimos confiar en ellos: son una decisión del equipo y lo decimos [README]. Por eso reportamos estructura, patrones y color por separado, y probamos 16 combinaciones de pesos como ataque [F3] [robustez]. Por ejemplo, KH0494 queda en el top 10 en el 94 % de esas combinaciones, aunque nunca en el top 5 [robustez]. El ranking final no sale del puntaje, sale de cuántos ataques resiste cada candidato [F14].

**3. «¿Por qué excluyen las cuerdas superiores?»**
La guía de Open Quipu las dibuja hacia arriba, no son colgantes [README]. En nuestros primeros candidatos, esas cuerdas eran la suma del grupo vecino, como describen los Ascher, y formaban grupos falsos de una cuerda que inflaban el puntaje: KH0359 y KH0007 caían a p 0,21 y 0,24 sin ellas [F2]. Además comprobamos que ninguna cuerda superior iguala un bloque estatal, local ni el total [F2]. Es una corrección de lectura del dato, no un ajuste para mejorar resultados; de hecho bajó el número de validados [F2] [F8].

**4. «¿Qué pasa si un vacío es cero?»**
Estaríamos inventando una suma. Las bases lo piden (un campo vacío no es un cero) [bases], y la regla es: ventana con un grupo incompleto, no se evalúa [README]. También en las mezclas: una mezcla que deja un vacío no cuenta, y si quedan menos de 20 mezclas evaluables, no damos p [README]. Esa corrección quitó validados falsos: de 33 validados, 25 tenían menos de la mitad de las mezclas evaluables [F8]. Cuando probamos quitar una cuerda como vacío, KH0494 y KH0008 pierden su única ventana completa; si la quitamos del todo, KH0494 se mantiene en 40 de 41 casos y KH0008 en 26 de 26 [F21].

**5. «¿Usaron IA?»**
Sí, y está declarado en el README como piden las bases: Claude Code ayudó a buscar literatura, leer las bases y escribir el código del buscador, del ranking y del visor [README]. El equipo revisó la regla, los resultados y los textos, y puede explicar cada módulo [README]. La regla y los criterios se fijaron antes de recorrer el corpus, y cada afirmación pasó por verificación contra los resultados [F4] [F13] [F22].

**6. «Si Incahuasi cuenta bienes, ¿por qué KH0494 es su mejor candidato?»**
Porque el método mide estructura numérica, no contenido. KH0494 viene de excavación controlada en un centro administrativo inca, el mejor contexto posible para contabilidad estatal [F17]. Pero según Urton y Chu el archivo registra productos guardados, no turnos de trabajo [F17], y nuestro control positivo muestra que la firma no distingue por sí sola los quipus administrativos conocidos [F11]. Por eso no lo leemos como un registro de mit'a. De sus hermanos del mismo hallazgo, solo él valida [F19].

**7. «Las bases piden cinco. ¿Por qué cuatro?»**
El ranking por robustez da cinco: KH0494, KH0008, KH0480, KH0131 y KH0408; sexto, KH0321 [F14]. Lo que cambia el orden entre el quinto y el sexto es la mezcla por grupos enteros: KH0408 la resiste (p 0,016) y KH0321 no (p 0,186) [robustez]. Pero KH0408 no es propio de Huánuco frente a las permutaciones (p 0,289) [F18], así que lo mostramos como quinto sin llamarlo candidato al género.

**8. «¿No será un efecto del registrador o del vocabulario de colores?»**
Lo probamos: el componente de color no difiere por registrador (Kruskal-Wallis p 0,57), aunque cada uno usa códigos distintos [F20]. Lo que sí pesa es el grado de detalle del color: con familias gruesas, KH0008 y KH0494 caen [F20]. Por eso decimos que dependen del color fino.

**9. «¿El modelo es una fuente fiable para buscar?»**
Es una reconstrucción moderna, y lo tratamos así. Las cuerdas 1–6 coinciden con el testimonio, pero hay elecciones del autor: la plata «60 y 60» queda en 60, el oro «3 de cada 100» en 120, la sal «60, 40 o 50» en 40; las subsidiarias y el grupo 5 no están en las cuerdas del testimonio [F13]. El total de 4.000 no aparece en el testimonio [F13]. Por eso la firma usa proporciones y relaciones, no valores exactos [README].

**10. «¿No cuentan dos veces el mismo quipu?»**
Buscamos duplicados y hermanos: en el top no hay duplicados [F1]. Las cuatro fichas del objeto de Berlín VA 42607 cuentan como un solo candidato, y leer el objeto completo no cambia KH0480 [F9] [F16].

---

## 3. Palabras y afirmaciones que hay que evitar

| Evitar | Decir en su lugar | Por qué |
|---|---|---|
| «descifrar», «desciframos», «leímos el quipu» | «encontramos una estructura numérica compatible» | Las bases: una coincidencia no es una traducción [bases] |
| «registra lo mismo», «es un registro de mit'a», «cuenta servicios como Huánuco» | «estructura compatible, sin que signifique que registre lo mismo» | F17 y la corrección de la frase 2 en `etnohistoria_iter4.md` |
| «prueba», «demostramos que es Huánuco», «confirmado» para un candidato | «evidencia», «candidato condicional» | Ningún candidato resiste todos los ataques [síntesis] |
| «top 5 validado» o el top 5 por puntaje (KH0358, KH0123, KH0536…) como respuesta | ranking por robustez y candidatos condicionales | F14, F22; KH0358 rechazado [F14] |
| «4 específicos» / «KH0480 es específico» | «3 específicos (KH0507, KH0008, KH0494); KH0480 y KH0131 en el límite» | Corrección de F22 |
| «no hay exceso global», «el corpus no muestra más que el azar» | «hay exceso, pero los modelos falsos dan uno parecido» | Falso según F13 |
| «formato contable inca común» como conclusión | «coincidencia de estructura numérica; la firma no distingue los administrativos» | Sobreafirma según `verificacion_iter5.md` (n.º 18) y F11 |
| «KH0008 tiene la misma estructura» | «lo separa de sus mezclas el color, no las sumas» | F18, F20 |
| «Incahuasi concentra los casos específicos» | «no se puede confirmar (Fisher 0,072, post hoc; faltan KH0608–KH0630)» | F18 |
| «Paracas», «Ica» como culturas o fechas | «lugar de hallazgo» o «rótulo de compra» | F9, F17 |
| «ninguna conclusión depende de nudos dudosos» | «ninguna cuerda de las ventanas del top 6 por robustez depende de nudos dudosos» | Sobreafirma según F22 / verif. 5 n.º 8 |
| «cuatro waranqas = 4.000 del testimonio» | «el 4.000 es una referencia administrativa de la organización; no está en el testimonio» | F13 [bases] |
| «primera evidencia de un impuesto inca» (atribuido a Urton y Chu) | «Science News lo presenta como posible primera evidencia» | Corrección en `etnohistoria_iter4.md` |
| «Ortiz de Zúñiga 1562» como fuente del modelo | «visita de Mori y Malpartida, 1549 (Helmer)» | F13 |
| «KH0321 es de Santa» | «sin procedencia» | F9 |
| «la IA encontró…» | «el equipo definió la regla; Claude Code ayudó a escribir el código» | README |
| Cifras de Incahuasi sin verificar (JC001–JC023 de 2016, el 11 % del ají) | omitirlas | No verificables según `verificacion_iter5.md` (n.º 25 y 30) |
