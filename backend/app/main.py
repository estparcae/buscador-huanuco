"""API del Buscador de Huánuco (FastAPI).

Rutas:
  /api/salud                 estado y número de registros
  /api/catalogo              colores Ascher, familias, grupos del modelo y parámetros de validación
  /api/registros             resúmenes (filtro=validados|evaluados|todos, q=texto)
  /api/registros/{clave}     un registro completo con sus cuerdas (clave = K, KH o QU)
  /api/sala                  las piezas de la sala, en orden
  /api/matriz                matriz de ataques de los candidatos
  /api/datos/{archivo}       resultados de la validación (validacion_*.json, ranking_*.csv, consenso…)
  /p/...                     las páginas estáticas de la plataforma que aún no se portaron a React
  /...                       el frontend compilado (SPA: cualquier ruta sin archivo cae en index.html)
"""
from __future__ import annotations

import os
from functools import lru_cache
from pathlib import Path

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from . import datos

RAIZ = datos.RAIZ
PLATAFORMA = RAIZ / "plataforma"
FRONT = Path(os.environ.get("QUIPU_FRONT") or RAIZ / "frontend" / "dist")


@lru_cache(maxsize=1)
def corpus() -> datos.Corpus:
    return datos.cargar()


def crear_app(cargar_corpus=corpus) -> FastAPI:
    app = FastAPI(title="Buscador de Huánuco", version="0.1.0", docs_url="/api/docs", openapi_url="/api/openapi.json")
    app.add_middleware(GZipMiddleware, minimum_size=1024, compresslevel=6)

    @app.get("/api/salud")
    def salud():
        c = cargar_corpus()
        return {"ok": True, "registros": len(c.registros) - 1}

    @app.get("/api/catalogo")
    def catalogo():
        return cargar_corpus().catalogo

    @app.get("/api/registros")
    def registros(filtro: str = Query("todos", pattern="^(validados|evaluados|todos)$"), q: str = Query("", max_length=80)):
        return cargar_corpus().lista(filtro, q)

    @app.get("/api/registros/{clave}")
    def registro(clave: str):
        r = cargar_corpus().buscar(clave)
        if r is None:
            raise HTTPException(404, f"No hay un registro {clave!r}.")
        return JSONResponse(r, headers={"Cache-Control": "public, max-age=3600"})

    @app.get("/api/sala")
    def sala():
        return cargar_corpus().sala()

    @app.get("/api/datos/{archivo}")
    def archivo_datos(archivo: str):
        # Solo los resultados publicados junto a la plataforma; el corpus completo va por /api/registros.
        if archivo not in datos.ARCHIVOS_PUBLICOS:
            raise HTTPException(404, f"No hay un archivo {archivo!r}.")
        f = datos.DIR_DATOS / archivo
        if not f.is_file():
            raise HTTPException(404, f"Falta {archivo!r}: corre el análisis.")
        tipo = "text/csv; charset=utf-8" if archivo.endswith(".csv") else "application/json"
        return FileResponse(f, media_type=tipo, headers={"Cache-Control": "public, max-age=3600"})

    @app.get("/api/matriz")
    def matriz():
        return cargar_corpus().matriz or {}

    # Páginas de la plataforma que siguen estáticas en esta etapa (validación, método, glosario…).
    if PLATAFORMA.exists():
        app.mount("/p", StaticFiles(directory=PLATAFORMA, html=True), name="plataforma")

    # Frontend compilado: archivos tal cual y, para cualquier otra ruta, index.html (enrutado del cliente).
    if FRONT.exists():
        app.mount("/assets", StaticFiles(directory=FRONT / "assets"), name="front-assets")

        @app.get("/{ruta:path}", include_in_schema=False)
        def spa(ruta: str):
            if ruta.startswith("api/"):
                raise HTTPException(404)
            f = (FRONT / ruta).resolve()
            if ruta and f.is_file() and FRONT.resolve() in f.parents:
                return FileResponse(f)
            return FileResponse(FRONT / "index.html", headers={"Cache-Control": "no-cache"})

    return app


app = crear_app()
