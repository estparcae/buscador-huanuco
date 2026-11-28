
import React from "react";
import QuipuReconstruction from "./QuipuReconstruction.jsx";

export default function HuanucoReference({ reference }) {
  if (!reference) {
    return <p className="note">Cargando modelo de Huánuco...</p>;
  }

  return (
    <section className="huanuco-panel">
      <header className="diagram-header">
        <div>
          <h2>Modelo de Huánuco</h2>
          <p className="note">
            Referencia {reference.reference_id} · {reference.cord_count} cuerdas
          </p>
        </div>
      </header>

      <div className="huanuco-totals">
        <div>
          <span>Servicios estatales</span>
          <strong>
            {reference.service_totals.State.toLocaleString("es-PE")}
          </strong>
        </div>

        <div>
          <span>Servicios locales</span>
          <strong>
            {reference.service_totals.Local.toLocaleString("es-PE")}
          </strong>
        </div>
      </div>

      <h3>Bloques de referencia</h3>

      <ul>
        {reference.blocks.map((block) => (
          <li key={block.id}>
            {block.name}: {block.calculated_total}
            {" / "}
            {block.expected_total}
          </li>
        ))}
      </ul>

      <h3>Reconstrucción visual</h3>

      <QuipuReconstruction
        khId={reference.reference_id}
        cords={reference.cords}
      />
    </section>
  );
}
