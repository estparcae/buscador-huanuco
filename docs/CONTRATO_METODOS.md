# Formato común de los métodos de comparación

Para que cualquier método (los tres del comparador, la firma v2 y la firma v3) se vea en el visor `visor-quipus` y pase por la misma validación.

## Unidad

Una **ficha KH** dentro de un QU: `(quipu_id, record_index, kh_id)`, como en `public/quipus.json` → `reconstructions`.

**Conteo acordado:** colgantes de nivel 1 de la edición Medium, más sus subsidiarias. Cada método declara qué excluye: cuerdas superiores (T), marcadores (M), grupo 0, vacíos. QU1001 no cuenta como registro del corpus.

## Archivo de salida por método

`public/metodos/<metodo>.json`:

```json
{
  "metodo": "v3_lr",
  "version": "2026-11-28",
  "descripcion": "Razón de verosimilitud Huánuco vs fondo, alineación flexible",
  "excluye": ["T", "TPA", "M", "K", "PA", "X", "A-F", "grupo 0"],
  "mayor_es_mejor": true,
  "registros": {
    "KH0494": {
      "quipu_id": "QU0478",
      "evaluable": true,
      "motivo_no_evaluable": null,
      "puntaje": 2.31,
      "alineacion": {
        "sentido": "registrado",
        "grupos_modelo": {
          "1": ["okr:cord:123", "okr:cord:124"],
          "2": ["okr:cord:125"],
          "3": [], "4": [], "6": [], "7": []
        }
      },
      "categorias": {"1": {"coincide": true, "detalle": "suma 120 (20,5 %) vs 20,6 %"}}
    }
  }
}
```

- `puntaje`: un número por registro. Si el método da distancias (menor es mejor), se declara con `"mayor_es_mejor": false`.
- `alineacion.grupos_modelo`: los `cord_id` de Medium que el método asigna a cada grupo del modelo (1, 2, 3, 4, 6, 7; el 5 es opcional). Con esto el visor resalta las cuerdas.
- `categorias`: opcional, en texto libre por grupo del modelo.

## Validación común

`analysis/validar_metodo.py --metodo public/metodos/<metodo>.json`:

1. **Mezclas dentro del registro:** el método debe exponer una función `puntuar(cuerdas) -> puntaje` en Python, o en JS vía Node, para recalcular sobre mezclas.
2. **Modelos falsos:** QU1001 con las sumas permutadas.
3. **Huánucos plantados:** recall.
4. **BH** sobre los registros evaluados.
5. **Consenso:** un candidato es fuerte si queda en el top 10 de al menos 3 de los 4 métodos y supera sus mezclas en ellos.
