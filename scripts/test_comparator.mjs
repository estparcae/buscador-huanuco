
import fs from "node:fs";
import { compareQuipus } from "../src/patternMatcher.js";

const reference = JSON.parse(
  fs.readFileSync("public/huanuco_reference.json", "utf8")
);

// Prueba de control: comparar Huánuco consigo mismo.
const referenceCords = reference.cords;
const candidateCords = reference.cords;

const result = compareQuipus(
  referenceCords,
  candidateCords,
  {
    referenceBlocks: reference.blocks,
  }
);

function printSequenceSummary(name, data) {
  console.log(`\n${name}`);

  console.log({
    referenceCount: data.referenceCount,
    candidateCount: data.candidateCount,
    alignedPairs: data.coverage.alignedPairs,
    gaps: data.coverage.gaps,
    colorMatchRate: data.coverage.colorMatchRate,
    meanValueDifference: data.coverage.meanValueDifference,
    bilateralCoverage: data.coverage.bilateralCoverage,
  });
}

console.log("\n========== PRUEBA DE CONTROL ==========");
console.log("Referencia: Huánuco");
console.log("Candidato: Huánuco");
console.log("Objetivo: comprobar la comparación del mismo quipu.");

printSequenceSummary(
  "1. ALINEAMIENTO GLOBAL",
  result.sequenceGlobal
);

printSequenceSummary(
  "2. COMPARACIÓN POR POSICIÓN",
  result.sequencePositional
);

printSequenceSummary(
  "3. CORRESPONDENCIA POR ATRIBUTOS",
  result.sequenceAttributes
);

console.log("\n4. TOPOLOGÍA");

console.log({
  reference: result.topology.reference,
  candidate: result.topology.candidate,
  differences: result.topology.differences,
});

console.log("\n5. GRUPOS");
console.log(
  "Nota: el análisis de grupos no es una prueba de identidad equivalente,",
  "porque Huánuco utiliza bloques explícitos y el comparador obtiene",
  "los grupos candidatos mediante okr_group_id."
);

console.log("\n========== FIN DE LA PRUEBA ==========");
