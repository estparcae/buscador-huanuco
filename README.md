# Visor de quipus

Visor de **Binary Warmis** para la Hackatón Global del Quipu. Permite buscar un quipu por ID, recorrer sus cuerdas en el orden registrado y consultar su posición, valor y código de color. Cuando el dibujo supera el ancho de la pantalla, aparece una miniatura para navegar por las cuerdas.

## Ejecutar el visor

Necesitas Node.js 22.12 o posterior con npm. También funciona con Node.js 20 a partir de la versión 20.19.

Clona el repositorio o descárgalo desde GitHub con **Code → Download ZIP** y descomprímelo. Abre una terminal en la carpeta que contiene `package.json` y ejecuta:

```sh
npm ci
npm run dev
```

Abre [http://localhost:5173](http://localhost:5173) o la dirección que indique Vite en la terminal. Antes, genera `public/quipus.json` con `python3 scripts/export_cords.py --db analysis/data/open-quipu/medium/quipus.sqlite`. Ese archivo es el corpus crudo y no se sube al repo: las bases prohíben redistribuir el dataset fuera del evento (§8).

Pulsa **Reconstrucción** en los quipus con datos estructurales de Medium. Cuando un ID QU reúne varias fichas, selecciona el código KH para ver cada una por separado. El esquema sigue las conexiones y el orden registrados y muestra las separaciones en centímetros. En los esquemas anchos puedes desplazarte horizontalmente.

## Generar un HTML para abrir sin servidor

Con las dependencias instaladas y Python 3 disponible como `python3`, ejecuta:

```sh
npm run offline
```

Abre `dist/visor-quipus.html` en el navegador. También puedes compartir ese archivo por separado, ya que contiene el código y los datos.

## Actualizar los datos desde SQLite

Este paso es opcional y requiere Python 3. Las bases SQLite se guardan localmente en la raíz del proyecto. Para exportar **Medium** (`quipus-medium.sqlite`), ejecuta:

```sh
python3 scripts/export_cords.py
```

Para volver a exportar **Small** (`quipus-small.sqlite`), ejecuta:

```sh
python3 scripts/export_cords.py --db quipus-small.sqlite
```

También puedes pasar la ruta de otra base mediante `--db`.

El script abre SQLite en modo de solo lectura y actualiza `public/quipus.json`. El visor conserva los IDs del catálogo `quipu`, incluidos los que todavía no tienen filas en `cord`. Si vas a compartir el HTML autónomo, vuelve a ejecutar `npm run offline` después de actualizar los datos.

## Análisis: búsqueda del modelo de Huánuco

La carpeta `analysis/` busca en el corpus Open Quipu (edición Medium) la firma del quipu de Huánuco de 1549 (ficha QU1001) y valida cada resultado contra el azar. Usa solo la biblioteca estándar de Python, más numpy para la firma v3.

```sh
git clone --depth 1 https://github.com/open-quipu/quipus.git analysis/data/open-quipu
cd analysis && python3 run.py --data data/open-quipu --reps 500   # firma v2, ~2 min
```

- **Firma v2** (`analysis/run.py`, `analysis/quipu/`): dos bloques de grupos con las proporciones 800 : 700 : 800 : 580 : 500 : 500, patrones y color. Resultados en `results/` (ranking, matriz de 8 ataques y fichas cuerda por cuerda).
- **Firma v3** (`analysis/v3/`): razón de verosimilitud contra un modelo de fondo del corpus, con 24 variantes documentales del modelo y alineación flexible. Se preregistró en `analysis/v3/PREREGISTRO.md` antes de correrla.
- **Loop de investigación** (`docs/loop/`): 30 hallazgos con su script en `analysis/explore/`. Resumen en `docs/loop/RESUMEN.md`.
- **Documentos:** glosario (`docs/GLOSARIO.md`), estado del arte (`docs/estado-del-arte.md`), plan de la firma v3 y formato común para los métodos de comparación (`docs/CONTRATO_METODOS.md`).

### Uso del corpus

- **Fuente:** Open Quipu (github.com/open-quipu/quipus), edición Medium, basada en OKR 2.1.0 (MIT). La tabla de colores Ascher sale de la edición Large. No se usaron datos fuera del corpus oficial.
- **Unidad:** cada ficha KH. Se toman las colgantes de nivel 1 con sus subsidiarias.
- **Exclusiones:** cuerdas no colgantes (T, TPA, M, K, PA, X, A–F) y grupo 0.
- **Valores:** un valor vacío nunca cuenta como cero.
- **Cobertura:** v2 evalúa 103 de 584 registros; v3, 242 o más.
- **Redistribución:** `viewer`/`data.json` y los JSON grandes no se suben al repo (bases §8); se generan con los scripts.

### Uso de herramientas de IA

Claude Code (Anthropic) ayudó a investigar la literatura, leer las bases, escribir el código de `analysis/` y redactar los documentos de `docs/`. El equipo revisó la regla, los resultados y los textos, y puede explicar cada módulo.

## Licencia

MIT (ver `LICENSE`).
