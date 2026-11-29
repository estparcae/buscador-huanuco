import ComparatorPanel from "./ComparatorPanel.jsx";
import React, { useEffect, useMemo, useRef, useState } from "react";
import { createRoot } from "react-dom/client";
import QuipuReconstruction from "./QuipuReconstruction.jsx";
import "./styles.css";
import HuanucoReference from "./HuanucoReference.jsx";
import Coincidencias from "./Coincidencias.jsx";
import ComoFunciona from "./ComoFunciona.jsx";
import Exposicion from "./Exposicion.jsx";

const guidePath = `${import.meta.env.BASE_URL}comofunciona`;
const talkPath = `${import.meta.env.BASE_URL}exposicion`;
const currentPath = window.location.pathname.replace(/\/$/, "");
const ReferencePage = { [guidePath]: ComoFunciona, [talkPath]: Exposicion }[currentPath];

function CordOverview({ count, viewport, onNavigate }) {
  const { width, scrollWidth, left } = viewport;
  const max = scrollWidth - width;
  const threads = useMemo(
    () => Array.from({ length: count }, (_, index) => `M${index + 0.5} 6v14`).join(""),
    [count],
  );

  return (
    <div className="cord-overview">
      <span>Vista general</span>
      <div className="overview-track">
        <svg aria-hidden="true" viewBox={`0 0 ${count} 26`} preserveAspectRatio="none">
          <path d={`M0 6H${count}${threads}`} vectorEffect="non-scaling-stroke" />
        </svg>
        <input
          type="range"
          min="0"
          max={max}
          value={Math.round(left)}
          style={{ "--visible-width": `${width * width / scrollWidth}px` }}
          aria-label="Vista general del quipu"
          onChange={(event) => onNavigate(event.target.valueAsNumber)}
          onKeyDown={(event) => {
            if (event.key === "ArrowLeft" || event.key === "ArrowRight") {
              event.preventDefault();
              const cordWidth = scrollWidth / count;
              onNavigate(left + (event.key === "ArrowLeft" ? -cordWidth : cordWidth));
            }
          }}
        />
      </div>
    </div>
  );
}

function CordDiagram({ cords }) {
  const scrollRef = useRef(null);
  const listRef = useRef(null);
  const [viewport, setViewport] = useState(null);

  function syncViewport() {
    const { clientWidth: width, scrollWidth, scrollLeft: left } = scrollRef.current;
    setViewport({ width, scrollWidth, left });
  }

  useEffect(() => {
    const observer = new ResizeObserver(syncViewport);
    observer.observe(scrollRef.current);
    observer.observe(listRef.current);
    return () => observer.disconnect();
  }, []);

  return (
    <>
      <div className="cord-scroll" ref={scrollRef} onScroll={syncViewport} tabIndex={0} aria-label="Dibujo de las cuerdas">
        <ol className="cords" ref={listRef} style={{ "--cord-count": cords.length }} aria-label="Cuerdas en orden registrado">
          {cords.map(({ cord_id, recorded_order, total_value, color_pattern }) => (
            <li className="cord" key={cord_id}>
              <span className="position">{recorded_order ?? ""}</span>
              <span className="thread" aria-hidden="true" />
              <span className="value">{total_value ?? ""}</span>
              <span className="color-code">{color_pattern ?? ""}</span>
            </li>
          ))}
        </ol>
      </div>
      {viewport && viewport.scrollWidth - viewport.width > 1 && (
        <CordOverview count={cords.length} viewport={viewport} onNavigate={(left) => {
          scrollRef.current.scrollLeft = left;
          syncViewport();
        }} />
      )}
    </>
  );
}

function Viewer({ quipus, reconstructions, reference, profiles }) {
  const [view, setView] = useState(() => window.location.hash === "#coincidencias" ? "matches" : "model");
  const [query, setQuery] = useState("");
  const [selectedId, setSelectedId] = useState(Object.keys(quipus)[0]);
  const [showReconstruction, setShowReconstruction] = useState(false);
  const [selectedRecords, setSelectedRecords] = useState({});
  const filter = query.trim().toUpperCase();
  const visibleIds = Object.keys(quipus).filter((id) => id.includes(filter));
  const cords = quipus[selectedId];
  const records = reconstructions[selectedId];
  const record = records?.[selectedRecords[selectedId] ?? 0];
  const canReconstruct = Boolean(record);
  const reconstructing = canReconstruct && showReconstruction;
  const reconstructedCords = useMemo(
    () => record && (record.cords ?? cords?.filter((cord) => cord.record_index === record.recordIndex)),
    [cords, record],
  );
  const cordCount = reconstructing ? reconstructedCords.length : cords?.length;

  function exploreMatch(quipuId, khId) {
    const recordIndex = reconstructions[quipuId]?.findIndex((item) => item.khId === khId) ?? -1;
    setQuery("");
    setSelectedId(quipuId);
    setShowReconstruction(recordIndex >= 0);
    if (recordIndex >= 0) {
      setSelectedRecords((current) => ({ ...current, [quipuId]: recordIndex }));
    }
    setView("corpus");
  }

  return (
    <>
      <header className="masthead">
        <h1>Visor de quipus</h1>
        <nav className="walkthrough-entry-links" aria-label="Guía y presentación">
          <a className="walkthrough-entry" href={guidePath}>Cómo funciona</a>
          <a className="walkthrough-entry" href={talkPath}>Exposición</a>
        </nav>
      </header>
      <nav className="viewer-tabs" aria-label="Vistas del visor">
        <button type="button" aria-pressed={view === "model"} onClick={() => setView("model")}>
          Modelo de Huánuco
        </button>
        <button type="button" aria-pressed={view === "matches"} onClick={() => setView("matches")}>
          Coincidencias encontradas
        </button>
        <button type="button" aria-pressed={view === "corpus"} onClick={() => setView("corpus")}>
          Explorar quipus
        </button>
      </nav>
      {view === "model" ? (
        <main className="viewer-model">
          <HuanucoReference reference={reference} />
        </main>
      ) : view === "matches" ? (
        <main className="viewer-model">
          <Coincidencias onExplore={exploreMatch} />
        </main>
      ) : (
        <main className="layout" aria-label="Explorar quipus">
          <aside className="card sidebar" aria-label="Buscar y seleccionar quipus">
            <form onSubmit={(event) => {
              event.preventDefault();
              if (visibleIds.length) setSelectedId(visibleIds.includes(filter) ? filter : visibleIds[0]);
            }}>
              <label htmlFor="quipu-search">Buscar por ID</label>
              <div className="search-field">
                <input id="quipu-search" type="search" placeholder="Ej. QU0001" value={query}
                       onChange={(event) => setQuery(event.target.value)} />
              </div>
            </form>
            <ul className="quipu-list">
              {visibleIds.map((id) => (
                <li key={id}>
                  <button type="button" aria-pressed={id === selectedId} onClick={() => setSelectedId(id)}>
                    {id}
                  </button>
                </li>
              ))}
            </ul>
            {!visibleIds.length && <p className="note">No se encontró ese quipu.</p>}
          </aside>

          <section className="card diagram" aria-labelledby="quipu-title">
            <header className="diagram-header">
              <div>
                <h2 id="quipu-title">{selectedId ?? "Visor de quipus"}</h2>
                {cordCount > 0 && <p className="note">{reconstructing ? record.khId : "Posición · valor · código de color"}</p>}
              </div>
              <div className="diagram-actions">
                {cordCount > 0 && (
                  <span className="cord-count">{cordCount} {cordCount === 1 ? "cuerda" : "cuerdas"}</span>
                )}
                {canReconstruct && (
                  <button type="button" className="reconstruction-toggle" aria-pressed={reconstructing}
                          onClick={() => setShowReconstruction(!showReconstruction)}>
                    Reconstrucción
                  </button>
                )}
                {reconstructing && records.length > 1 && (
                  <select className="reconstruction-toggle" aria-label="Ficha KH"
                          value={selectedRecords[selectedId] ?? 0}
                          onChange={(event) => setSelectedRecords({
                            ...selectedRecords, [selectedId]: Number(event.target.value),
                          })}>
                    {records.map(({ khId }, index) => <option key={khId} value={index}>{khId}</option>)}
                  </select>
                )}
              </div>
            </header>
            {reconstructing ? (
              <QuipuReconstruction key={`${selectedId}/${record.khId}`} khId={record.khId} cords={reconstructedCords} />
            ) : cords?.length ? (
              <CordDiagram key={selectedId} cords={cords} />
            ) : <p className="note">{selectedId
              ? "El quipu figura en el catálogo del SQLite, pero la tabla de cuerdas no tiene registros para este ID."
              : "El corpus está vacío."}</p>}
          </section>

          {record && reconstructedCords?.length > 0 && (
            <ComparatorPanel
              reference={reference}
              candidateCords={reconstructedCords}
              khId={record.khId}
            />
          )}
        </main>
      )}
      <footer className="credits">
        Made by <strong>Binary Warmis</strong> para la Hackatón Global del Quipu
      </footer>
      
    </>
  );
}


function App() {
  const [data, setData] = useState(null);
  const [failed, setFailed] = useState(false);

  useEffect(() => {
    const controller = new AbortController();

    async function loadJson(filename) {
      const response = await fetch(
        `${import.meta.env.BASE_URL}${filename}`,
        { signal: controller.signal },
      );

      if (!response.ok) {
        throw new Error(`No se pudo cargar ${filename}: HTTP ${response.status}`);
      }

      return response.json();
    }

    async function load() {
      try {
        if (ReferencePage) {
          setData({ reference: await loadJson("huanuco_reference.json") });
          return;
        }
        const embedded = document.getElementById("embedded-quipus");

        const [quipusData, reference, profiles] = await Promise.all([
          embedded
            ? Promise.resolve(JSON.parse(embedded.textContent))
            : loadJson("quipus.json"),
          loadJson("huanuco_reference.json"),
          loadJson("corpus_profiles.json"),
        ]);

        setData({
          quipus: quipusData,
          reference,
          profiles,
        });
      } catch (error) {
        if (error.name !== "AbortError") {
          console.error("Error cargando los datos:", error);
          setFailed(true);
        }
      }
    }

    load();

    return () => controller.abort();
  }, []);

  if (failed) {
    return (
      <p className="status" role="alert">
        {ReferencePage
          ? "No se pudo cargar el modelo de Huánuco."
          : "No se pudieron cargar los datos del corpus o del modelo de Huánuco. Revisa que los tres archivos JSON estén dentro de public/."}
      </p>
    );
  }

  if (!data) {
    return <p className="status" role="status">Cargando quipus…</p>;
  }

  if (ReferencePage) {
    return <ReferencePage reference={data.reference} />;
  }

  const legacyRecord = data.quipus.reconstruction;
  const reconstructions =
    data.quipus.reconstructions ??
    (legacyRecord ? { [legacyRecord.quipuId]: [legacyRecord] } : {});

  return (
    <Viewer
      quipus={data.quipus.quipus ?? data.quipus}
      reconstructions={reconstructions}
      reference={data.reference}
      profiles={data.profiles}
    />
  );
}


createRoot(document.getElementById("root")).render(<App />);
