# Iteración del loop de investigación · Buscador de Huánuco

Eres el coordinador. Corre UNA iteración y termina. Ventana del loop: hasta el **sábado 28-nov-2026 09:00 (America/Lima)**. El cierre de entregas es el domingo 29 a las 09:15.

Guía oficial para leer fichas: /root/.claude/uploads/b5234765-46f2-5943-8594-f66c7a18e998/d4a3f7cb-guia-reconstruir-un-quipu.pdf (pásala a los subagentes que lean datos).

Rutas: repo `/home/user/referentes/hackathon-quipu` · corpus `/tmp/claude-0/-home-user-referentes/b5234765-46f2-5943-8594-f66c7a18e998/scratchpad/oq/quipus` (si no existe: `git clone --depth 1 https://github.com/open-quipu/quipus.git` ahí) · estado `loop/STATE.md` · hallazgos `loop/FINDINGS.md`.

## Reglas que no se rompen

1. **Solo el corpus oficial** (Open Quipu, ediciones Small/Medium/Large) y la ficha QU1001. Usar otros datos descalifica. La literatura sirve solo para contexto y para verificar afirmaciones.
2. **Un vacío no es cero.** Toda prueba que trate un vacío como cero va etiquetada «sensibilidad», nunca como resultado principal.
3. **Ningún hallazgo entra al pitch sin pasar al Escéptico.** Estados: `PROPUESTO` → `EN PRUEBA` → `CONFIRMADO` | `DÉBIL` | `RECHAZADO`. Solo `CONFIRMADO` toca `results/`, el visor o el README.
4. **Toda cifra tiene script.** Cada exploración vive en `explore/<id>_<nombre>.py`, corre con `python3 explore/<archivo> --data <corpus>`, imprime sus números y es reproducible (semilla fija).
5. **Regla antes que datos.** Cada hipótesis declara su criterio de coincidencia y su modelo nulo ANTES de ver el resultado; se anota en STATE.md con hora.
6. **Contar lo que no se pudo evaluar** en cada prueba.
7. No reescribir `quipu/` ni `run.py` salvo para incorporar algo CONFIRMADO; correr `python3 run.py --data <corpus>` después y revisar que el top 5 cambie solo por esa razón.
8. Presupuesto: como máximo 4 subagentes por iteración, en paralelo y en primer plano.

## Pasos

1. Lee `loop/STATE.md` y `loop/FINDINGS.md`. Mira la hora (`TZ=America/Lima date`).
2. **Si son las 08:00 o más tarde en Lima, corre la iteración final** (abajo) y no la normal.
3. Elige del backlog las 2 hipótesis de mayor valor que nadie tomó (prioridad: lo que puede cambiar o invalidar el top 5 > lo que suma evidencia específica de Huánuco > lo visual). Márcalas `EN PRUEBA` con hora.
4. Lanza en paralelo, con el Agent tool (`subagent_type: general-purpose`, `run_in_background: false`), estos roles. Pásale a cada uno las rutas, las reglas de arriba y su tarea exacta:
   - **Explorador A** y **Explorador B**: uno por hipótesis. Escribe el script, lo corre, devuelve: criterio, nulo, cifras reales vs nulas, registros afectados (KH), qué no se pudo evaluar, y una propuesta de estado. No toca `quipu/` ni `results/`.
   - **Escéptico**: toma los hallazgos `PROPUESTO` de iteraciones anteriores (o, si no hay, el top 5 actual) e intenta romperlos: otro modelo nulo (mezcla por grupos, mezcla entre registros, orden invertido), duplicados y pares de quipus, sensibilidad a pesos y umbrales, tamaño del quipu, comparaciones múltiples, errores de lectura de nudos. Devuelve un veredicto por hallazgo: CONFIRMADO / DÉBIL / RECHAZADO, con la cifra que lo decide.
   - **Verificador** (cada iteración impar) **o Etnohistoriador** (cada iteración par):
     - Verificador: revisa afirmaciones del informe `reports/Hackathon Quipu estado del arte.md`, del README y de `results/top.md` (DOIs, fechas, procedencias, números de la ficha QU1001 contra la visita de 1549 y Murra, sumas del pptx). Lista cada dato falso o sin fuente.
     - Etnohistoriador: para los candidatos del top 10, procedencia, periodo (Inca / colonial / anterior), museo, quipus hermanos de la misma tumba o colección, y literatura que los mencione (Santa = censos coloniales de Medrano y Urton). Señala si un candidato es implausible para el género por cronología o región.
5. Integra: actualiza `FINDINGS.md` (una entrada por hallazgo: id, hipótesis, criterio, nulo, cifras, KH, estado, script, hora) y `STATE.md` (backlog, tomadas, cerradas, hipótesis nuevas que surgieron). Agrega al backlog toda arista nueva que traigan los subagentes.
6. Si algo quedó CONFIRMADO y cambia la solución, incorpóralo (regla 7) y anótalo en «Cambios a la solución» de STATE.md.
7. Commit y push a `claude/hackathon-quipus-research-vnp8nf` (mensaje: `loop iter N: …`, con las líneas de atribución de la sesión).
8. Responde al usuario en 5 líneas como máximo: qué se probó, qué se confirmó o rechazó, y qué sigue.

## Iteración final (08:00 Lima o más tarde)

1. Sin hipótesis nuevas. Un Escéptico revisa todos los `PROPUESTO` y `EN PRUEBA` pendientes; lo que no se confirme queda DÉBIL.
2. Incorpora lo CONFIRMADO, corre `run.py`, regenera `viewer/data.json` y republica el visor (Artifact, mismo `file_path`, con `files: {"data.json": ...}`).
3. Escribe `loop/RESUMEN.md`: hallazgos confirmados (con cifras), rechazados (y por qué: sirve para el pitch), límites, y 3 frases para las slides.
4. Actualiza el README (Validación y Límites) con lo confirmado.
5. Borra la tarea programada del loop (`delete_trigger` con el id anotado en STATE.md).
6. Commit, push y resumen al usuario.
