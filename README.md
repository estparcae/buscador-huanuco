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
