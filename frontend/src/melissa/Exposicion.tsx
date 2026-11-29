import { useEffect, useRef } from "react";
import type React from "react";
import type { Coincidencia, ReferenciaHuanuco } from "./tipos";

// «Exposición» (Melissa): la charla del proyecto en láminas, con contadores animados.
import {
  bestHuanucoTrial, HuanucoDistribution, HuanucoLayoutCards, HuanucoPairingsTable,
  HuanucoStructureBreakdown, HuanucoTrialsTable, Slide, walkthroughSections,
} from "./ComoFunciona";
import { HuanucoShareChart } from "./HuanucoReference";
import QuipuReconstruction from "./QuipuReconstruction";
import { coincidencias } from "./datos";

const whole = new Intl.NumberFormat("es-ES", { useGrouping: "always" } as unknown as Intl.NumberFormatOptions);
const points = new Intl.NumberFormat("es", { minimumFractionDigits: 2, maximumFractionDigits: 2 });
const percent = new Intl.NumberFormat("es", { style: "percent", minimumFractionDigits: 1, maximumFractionDigits: 1 });
const rawScore = new Intl.NumberFormat("es", { minimumFractionDigits: 3, maximumFractionDigits: 3 });
const oneDecimal = new Intl.NumberFormat("es", { maximumFractionDigits: 1 });

const example: Coincidencia = coincidencias.find(({ kh }) => kh === "KH0408")!;
const firstTrialGroups = ["1–6", "7–11", "12–16", "17–21", "22–26", "27–31"];

// Ranking y pruebas superadas en docs/loop/robustez_iter3.md. Evidencias en results/fichas/.
const evidence: [string, number, string][] = [
  ["KH0494", 6, "Incahuasi. También supera las mezclas al quitar el color."],
  ["KH0008", 5, "Los rasgos de color explican por qué supera sus mezclas."],
  ["KH0480", 4, "Pachacamac. Resiste la mezcla de grupos enteros."],
  ["KH0131", 4, "Ica. Los dos grupos finales son de una cuerda cada uno y sus sumas son iguales."],
  ["KH0408", 4, "Cerca de Callango. Supera sus mezclas incluso con categorías de color más amplias."],
];

function CountUp({ value, format, delay = 240 }: { value: number; format: Intl.NumberFormat; delay?: number }) {
  const final = format.format(value);
  const { style, minimumFractionDigits, maximumFractionDigits } = format.resolvedOptions();
  return (
    <>
      <span className="exposition-counter-label">{final}</span>
      <span aria-hidden="true" data-count-to={value} data-count-delay={delay}
            data-count-style={style} data-count-min={minimumFractionDigits} data-count-max={maximumFractionDigits}>
        {final}
      </span>
    </>
  );
}

function animateCounters(section: Element) {
  const counters = Array.from(section.querySelectorAll<HTMLElement>("[data-count-to]"), (element) => {
    const { countTo, countDelay, countStyle, countMin, countMax } = element.dataset;
    const formatter = new Intl.NumberFormat("es", {
      style: countStyle as Intl.NumberFormatOptions["style"],
      minimumFractionDigits: Number(countMin),
      maximumFractionDigits: Number(countMax),
    });
    element.textContent = formatter.format(0);
    return { element, formatter, value: Number(countTo), delay: Number(countDelay) };
  });
  if (!counters.length) return;

  const start = performance.now();
  let frame = 0;
  function tick(now: number) {
    let running = false;
    for (const { element, formatter, value, delay } of counters) {
      const progress = Math.max(0, Math.min(1, (now - start - delay) / 820));
      const eased = 1 - (1 - progress) ** 3;
      element.textContent = formatter.format(eased * value);
      if (progress < 1) running = true;
    }
    if (running) frame = requestAnimationFrame(tick);
  }
  frame = requestAnimationFrame(tick);
  return () => cancelAnimationFrame(frame);
}

function renderModelShare(value: number, order: number) {
  return <CountUp value={value} format={percent} delay={240 + order * 130} />;
}

export default function Exposicion({ reference }: { reference: ReferenciaHuanuco }) {
  const mainRef = useRef<HTMLElement>(null);
  const referenceId = reference.source_quipu_id ?? reference.reference_id;
  const modelTotal = reference.service_totals.State! + reference.service_totals.Local!;
  const candidateTotal = example.grupos.reduce((sum, group) => sum + group.suma, 0);
  const firstGroup = example.grupos.find(({ grupo_modelo }) => grupo_modelo === 1)!;
  const closeCount = example.grupos.filter(({ coincide }) => coincide).length;
  const firstModelGroup = reference.model_group_spacing.find(({ model_group }) => model_group === 1);
  const firstModelSum = reference.blocks.find(({ start_order }) => start_order === firstModelGroup!.first_order)!.calculated_total;
  const scoreParts = [
    ["estructura", "Estructura", "Reparto de cantidades y de cuerdas, cierres y sumas exactas"],
    ["patrones", "Patrones", "Repeticiones, alternancias y otros rasgos de las cuerdas"],
    ["color", "Color", "Relaciones entre colores dominantes y uniformidad de los grupos"],
  ];

  useEffect(() => {
    if (!("IntersectionObserver" in window) || window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;

    const main = mainRef.current;
    if (!main) return;
    const sections = main.querySelectorAll(".walkthrough-content");
    const cancelCounters: (() => void)[] = [];
    const observer = new IntersectionObserver((entries) => {
      for (const { isIntersecting, target } of entries) {
        if (!isIntersecting) continue;
        const cancel = animateCounters(target);
        if (cancel) cancelCounters.push(cancel);
        target.classList.add("is-revealed");
        observer.unobserve(target);
      }
    }, { rootMargin: "0px 0px -8% 0px" });

    main.dataset.revealReady = "true";
    sections.forEach((section) => observer.observe(section));

    return () => {
      observer.disconnect();
      cancelCounters.forEach((cancel) => cancel());
      delete main!.dataset.revealReady;
    };
  }, []);

  return (
    <div className="walkthrough exposition">
      <header className="walkthrough-header">
        <nav aria-label="Pantallas de la exposición">
          {walkthroughSections.map(([id, label]) => <a key={id} href={`#${id}`}>{label}</a>)}
        </nav>
        <a href="/como-funciona">Cómo funciona</a>
      </header>

      <main ref={mainRef}>
        <Slide id="pregunta" title="¿Qué quipus del corpus Medium se parecen más al modelo de Huánuco?">
          <p className="walkthrough-lead">Cinco candidatos y la evidencia detrás de su selección.</p>
          <div className="walkthrough-artifact">
            <QuipuReconstruction khId={referenceId} cords={reference.cords} modelGroups={reference.model_group_spacing} draw />
          </div>
        </Slide>

        <Slide id="modelo" title="Dos bloques, seis grupos comparables">
          <HuanucoShareChart reference={reference} labelledBy="modelo-title" renderShare={renderModelShare as unknown as (v: number, orden: number) => string} />
          <p className="walkthrough-caption">
            Total de los seis grupos <strong>{whole.format(modelTotal)}</strong>. El grupo 5 registra otros servicios y queda fuera de la suma.
          </p>
        </Slide>

        <Slide id="algoritmo" title="Dos formas de aplicar el modelo de Huánuco">
          <p className="walkthrough-lead">Los números indican grupos de Huánuco.</p>
          <HuanucoLayoutCards />
        </Slide>

        <Slide id="pruebas" title={`Cómo encontramos el mejor tramo de ${example.kh}`}>
          <p className="walkthrough-caption">Rango <strong>1–31</strong> de KH0408 y sus seis grupos registrados</p>
          <ul className="walkthrough-range-groups" aria-label="Grupos registrados en las cuerdas 1 a 31">
            {firstTrialGroups.map((group) => <li key={group}>{group}</li>)}
          </ul>
          <p className="walkthrough-caption">Seis rangos · {example.tramo.evaluados} pruebas</p>
          <HuanucoTrialsTable />
        </Slide>

        <Slide id="emparejamientos" title="Qué cuerdas se comparan en cada grupo">
          <p className="walkthrough-caption">
            KH0408 · cuerdas <strong>{bestHuanucoTrial.inicio}–{bestHuanucoTrial.fin}</strong> · orden del dibujo de Huánuco
          </p>
          <HuanucoPairingsTable reference={reference} highlightGroup={1} />
        </Slide>

        <Slide id="grupo" title="Cómo calculamos el porcentaje del grupo 1">
          <div className="walkthrough-grid">
            <div className="walkthrough-card">
              <h3>Huánuco · cuerdas 1–2</h3>
              <strong><CountUp value={firstGroup.proporcion_modelo} format={percent} /></strong>
              <span>{whole.format(firstModelSum)} ÷ {whole.format(modelTotal)}</span>
            </div>
            <div className="walkthrough-card" data-tone="local">
              <h3>KH0408 · cuerdas 12–16</h3>
              <strong><CountUp value={firstGroup.proporcion} format={percent} delay={360} /></strong>
              <span>{firstGroup.suma} ÷ {candidateTotal}</span>
            </div>
          </div>
          <p className="walkthrough-caption">
            Diferencia · <strong><CountUp value={Math.abs(firstGroup.proporcion - firstGroup.proporcion_modelo) * 100} format={oneDecimal} delay={500} /> puntos porcentuales</strong>
          </p>
        </Slide>

        <Slide id="reparto" title={`${closeCount} de ${example.grupos.length} grupos cercanos a Huánuco`}>
          <HuanucoDistribution brief />
        </Slide>

        <Slide id="puntaje" title="Cómo repartimos los 100 puntos de la firma v2">
          <div className="walkthrough-grid walkthrough-score">
            {scoreParts.map(([key, label, description], index) => {
              const value = example.aportes[key as keyof Coincidencia["aportes"]] * 100;
              const max = example.pesos[key as keyof Coincidencia["pesos"]] * 100;
              return (
                <div className="walkthrough-card" key={key} style={{ "--score-delay": `${240 + index * 100}ms` } as React.CSSProperties}>
                  <h3>{label}</h3>
                  <p>{description}</p>
                  <strong><CountUp value={value} format={points} delay={240 + index * 100} /> <small>de {max} puntos</small></strong>
                  <div className="walkthrough-track" aria-hidden="true"><span style={{ width: `${value / max * 100}%` }} /></div>
                </div>
              );
            })}
          </div>
          <p className="walkthrough-caption">
            KH0408 · <strong><CountUp value={bestHuanucoTrial.puntaje * 100} format={oneDecimal} delay={560} /> de 100</strong>
            {" · "}{rawScore.format(bestHuanucoTrial.puntaje)} en el visor
          </p>
          <HuanucoStructureBreakdown />
        </Slide>

        <Slide id="resultados" title="Los cinco primeros por robustez">
          <div className="huanuco-group-table-scroll" role="region" aria-label="Ranking y evidencia" tabIndex={0}>
            <table className="huanuco-group-table exposition-ranking">
              <thead><tr><th scope="col">Quipu</th><th scope="col">Pruebas superadas</th><th scope="col">Grupos cercanos</th><th scope="col">Evidencia</th></tr></thead>
              <tbody>
                {evidence.map(([id, passed, detail], index) => {
                  const { grupos } = coincidencias.find(({ kh }) => kh === id)!;
                  return (
                    <tr key={id} style={{ "--rank-delay": `${220 + index * 155}ms` } as React.CSSProperties}>
                      <th scope="row">{index + 1}. {id}</th>
                      <td>{passed} de 6</td>
                      <td>{grupos.filter(({ coincide }) => coincide).length} de {grupos.length}</td>
                      <td>{detail}</td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
          <p className="note exposition-note">Un grupo es cercano si su proporción se aparta como máximo 5 puntos porcentuales de la de Huánuco.</p>
          <div className="walkthrough-card exposition-tiebreak">
            <h3>Desempate entre el quinto y el sexto</h3>
            <p>Ambos superaron 4 de 6 pruebas. Comparamos cuántas de las 179 versiones con sumas reordenadas igualaron o superaron al modelo de Huánuco.</p>
            <div className="exposition-calculations">
              <p>5.º KH0408 <strong>51 de 179</strong></p>
              <p>6.º KH0321 <strong>123 de 179</strong></p>
            </div>
            <p>KH0408 queda quinto en robustez y se presenta como candidato exploratorio.</p>
          </div>
        </Slide>
      </main>
    </div>
  );
}
