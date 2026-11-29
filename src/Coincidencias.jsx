import React, { useState } from "react";
import coincidencias from "./coincidencias.json";

const formatShare = new Intl.NumberFormat("es", {
  style: "percent",
  minimumFractionDigits: 1,
  maximumFractionDigits: 1,
});
const formatScore = new Intl.NumberFormat("es", { minimumFractionDigits: 3, maximumFractionDigits: 3 });
const seriesColors = ["#78c7a8", "#81b5ee", "#e79d86", "#c4a3ed", "#e3cb78", "#82c8d4"];
const referenceGroups = coincidencias[0].grupos;
const gridStep = 0.1;
const maxShare = Math.ceil(
  Math.max(...coincidencias.flatMap(({ grupos }) =>
    grupos.flatMap(({ proporcion, proporcion_modelo }) => [proporcion, proporcion_modelo]),
  )) / gridStep,
) * gridStep;
const gridLevels = Array.from({ length: Math.round(maxShare / gridStep) }, (_, i) => (i + 1) * gridStep);
const radius = 151;

function radarPoint(index, distance) {
  const angle = index * 2 * Math.PI / referenceGroups.length - Math.PI / 2;
  return [260 + Math.cos(angle) * distance, 190 + Math.sin(angle) * distance];
}

function radarPolygon(proportions) {
  return proportions.map((share, index) => radarPoint(index, radius * share / maxShare).join(",")).join(" ");
}

function MatchRadar({ selectedId, onSelect }) {
  const series = coincidencias.map((match, index) => ({ ...match, index, color: seriesColors[index] }));
  const selectedSeries = series.find(({ kh }) => kh === selectedId);
  const drawOrder = selectedSeries ? [...series.filter(({ kh }) => kh !== selectedId), selectedSeries] : series;

  return (
    <div className="match-radar">
      <svg className="match-radar-chart" viewBox="0 0 520 380" role="img" aria-labelledby="radar-title radar-desc">
        <title id="radar-title">Proporciones de los seis grupos frente a Huánuco</title>
        <desc id="radar-desc">
          Cada eje representa un grupo. La distancia al centro indica qué porcentaje aporta ese grupo
          al total de los seis. La línea discontinua representa a Huánuco.
        </desc>
        <g className="match-radar-grid" aria-hidden="true">
          {gridLevels.map((level) => (
            <polygon key={level} points={radarPolygon(referenceGroups.map(() => level))} />
          ))}
          {referenceGroups.map(({ grupo_modelo }, index) => {
            const [x, y] = radarPoint(index, radius);
            return <line key={grupo_modelo} x1="260" y1="190" x2={x} y2={y} />;
          })}
        </g>
        {drawOrder.map(({ kh, grupos, color }) => (
          <polygon key={kh} className="match-radar-series"
                   data-active={selectedId === kh} data-muted={Boolean(selectedId && selectedId !== kh)}
                   style={{ "--series-color": color }} points={radarPolygon(grupos.map(({ proporcion }) => proporcion))}>
            <title>{kh}</title>
          </polygon>
        ))}
        <polygon className="match-radar-reference"
                 points={radarPolygon(referenceGroups.map(({ proporcion_modelo }) => proporcion_modelo))}>
          <title>Modelo de Huánuco</title>
        </polygon>
        <g className="match-radar-labels" aria-hidden="true">
          {referenceGroups.map(({ grupo_modelo }, index) => {
            const [x, y] = radarPoint(index, radius + 25);
            const anchor = index % 3 === 0 ? "middle" : index < 3 ? "start" : "end";
            return <text key={grupo_modelo} x={x} y={y} textAnchor={anchor} dominantBaseline="middle">Grupo {grupo_modelo}</text>;
          })}
          {gridLevels.map((level) => {
            const [, y] = radarPoint(0, radius * level / maxShare);
            return <text key={level} className="match-radar-tick" x="269" y={y + 4}>{Math.round(level * 100)} %</text>;
          })}
        </g>
      </svg>
      <div className="match-radar-legend" aria-label="Series del gráfico">
        <p className="match-radar-key"><span className="match-radar-swatch reference" aria-hidden="true" /> Huánuco · referencia</p>
        <ul>
          {series.map(({ kh, provenance, color, grupos, index }) => (
            <li key={kh}>
              <button type="button" className="match-select" aria-pressed={selectedId === kh}
                      onClick={() => onSelect(selectedId === kh ? null : kh)}>
                <span className="match-radar-key">
                  <span className="match-radar-swatch" style={{ "--series-color": color }} aria-hidden="true" />
                  <strong>{kh}</strong>
                  <span className="match-radar-count">{grupos.filter(({ coincide }) => coincide).length} de {grupos.length}</span>
                </span>
                <small>{index + 1}.º · {provenance || "Procedencia sin registrar"}{index === 5 && " · Comparación"}</small>
              </button>
            </li>
          ))}
        </ul>
      </div>
    </div>
  );
}

function cordOrders(orders) {
  if (orders.length > 1 && orders.every((order, index) => order === orders[0] + index)) {
    return `${orders[0]}–${orders.at(-1)}`;
  }
  return orders.join(", ");
}

function MatchDetails({ match, onExplore }) {
  return (
    <section className="match-details" aria-labelledby="match-detail-title">
      <h3 id="match-detail-title">Detalle de {match.kh}</h3>
      <div className="match-actions">
        <p className="note">Puntaje de la firma v2: {formatScore.format(match.puntaje)}</p>
        <button type="button" className="reconstruction-toggle" onClick={() => onExplore(match.quipu_id, match.kh)}>
          Abrir {match.quipu_id} en el visor
        </button>
      </div>
      <div className="huanuco-group-table-scroll">
        <table className="huanuco-group-table" aria-label={`Grupos de ${match.kh} frente al modelo de Huánuco`}>
          <thead>
            <tr>
              <th scope="col">Grupo del modelo</th>
              <th scope="col">Cuerdas de {match.kh}</th>
              <th scope="col">Suma</th>
              <th scope="col">Huánuco</th>
              <th scope="col">{match.kh}</th>
              <th scope="col">Proporción cercana</th>
            </tr>
          </thead>
          <tbody>
            {match.grupos.map((group) => (
              <tr key={group.grupo_modelo}>
                <th scope="row">{group.grupo_modelo}</th>
                <td>{cordOrders(group.cuerdas)}</td>
                <td>{group.suma}</td>
                <td>{formatShare.format(group.proporcion_modelo)}</td>
                <td>{formatShare.format(group.proporcion)}</td>
                <td className={group.coincide ? "match-yes" : "note"}>{group.coincide ? "Sí" : "No"}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </section>
  );
}

export default function Coincidencias({ onExplore }) {
  const [selectedId, setSelectedId] = useState(null);
  const selected = coincidencias.find(({ kh }) => kh === selectedId);

  return (
    <section className="huanuco-panel" aria-labelledby="matches-title">
      <header className="diagram-header">
        <div>
          <h2 id="matches-title">Coincidencias encontradas</h2>
          <p className="note">Cinco primeros candidatos del ranking por robustez · corpus Medium</p>
        </div>
      </header>
      <p className="huanuco-intro huanuco-wide-intro">
        Cada eje muestra el porcentaje que un grupo aporta al total de los seis. La línea
        discontinua es el modelo de Huánuco. Selecciona un quipu para destacar su perfil y
        ver las cuerdas comparadas.
      </p>
      <MatchRadar selectedId={selectedId} onSelect={setSelectedId} />
      <p className="note">Los recuentos indican cuántos grupos están a 5 puntos porcentuales o menos del modelo.</p>
      {selected && <MatchDetails match={selected} onExplore={onExplore} />}
    </section>
  );
}
