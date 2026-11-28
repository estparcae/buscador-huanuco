
import fs from "node:fs";
import path from "node:path";
import { compareQuipus } from "../src/patternMatcher.js";

// ========================================
// 1. CARGA DE DATOS
// ========================================

const quipusData = JSON.parse(
  fs.readFileSync("public/quipus.json", "utf8")
);

const reference = JSON.parse(
  fs.readFileSync("public/huanuco_reference.json", "utf8")
);

const referenceCords = reference.cords;
const referenceBlocks = reference.blocks ?? [];

// ========================================
// 2. FUNCIONES AUXILIARES
// ========================================

function mean(values) {
  const valid = values.filter(
    (value) => Number.isFinite(value)
  );

  if (!valid.length) return null;

  return valid.reduce((sum, value) => sum + value, 0)
    / valid.length;
}

function median(values) {
  const valid = values
    .filter((value) => Number.isFinite(value))
    .sort((a, b) => a - b);

  if (!valid.length) return null;

  const middle = Math.floor(valid.length / 2);

  return valid.length % 2
    ? valid[middle]
    : (valid[middle - 1] + valid[middle]) / 2;
}

function extractMetrics(result) {
  const methods = [
    ["global", result.sequenceGlobal],
    ["positional", result.sequencePositional],
    ["attributes", result.sequenceAttributes],
  ];

  const output = {};

  for (const [name, data] of methods) {
    const coverage = data.coverage;

    output[name] = {
      referenceCount: data.referenceCount,
      candidateCount: data.candidateCount,
      alignedPairs: coverage.alignedPairs,
      gaps: coverage.gaps,
      bilateralCoverage: coverage.bilateralCoverage,
      referenceCoverage: coverage.referenceCoverage,
      candidateCoverage: coverage.candidateCoverage,
      colorMatchRate: coverage.colorMatchRate,
      meanValueDifference: coverage.meanValueDifference,
      normalizedCost: data.normalizedCost ?? null,
      threshold: data.threshold ?? null,
      matchingStrategy: data.matchingStrategy ?? null,
    };
  }

  return output;
}

function summarizeMethod(records, method) {
  const metrics = records
    .map((record) => record.methods[method]);

  return {
    recordsEvaluated: metrics.length,

    averageAlignedPairs: mean(
      metrics.map((item) => item.alignedPairs)
    ),

    averageBilateralCoverage: mean(
      metrics.map((item) => item.bilateralCoverage)
    ),

    medianBilateralCoverage: median(
      metrics.map((item) => item.bilateralCoverage)
    ),

    averageColorMatchRate: mean(
      metrics.map((item) => item.colorMatchRate)
    ),

    averageValueDifference: mean(
      metrics.map((item) => item.meanValueDifference)
    ),

    averageNormalizedCost: mean(
      metrics.map((item) => item.normalizedCost)
    ),

    recordsWithNoPairs: metrics.filter(
      (item) => item.alignedPairs === 0
    ).length,
  };
}

// ========================================
// 3. EVALUACIÓN DEL CORPUS
// ========================================

const evaluatedRecords = [];
const skippedRecords = [];

const quipuEntries = Object.entries(
  quipusData.reconstructions ?? {}
);

console.log("\n========== EVALUACIÓN DEL CORPUS ==========");
console.log(`Referencia: ${reference.reference_id}`);
console.log(`Quipus encontrados: ${quipuEntries.length}`);

for (const [quipuId, records] of quipuEntries) {
  const allCords = quipusData.quipus[quipuId] ?? [];

  for (const record of records) {
    const khId = record.khId;

    const candidateCords = record.cords ??
      allCords.filter(
        (cord) => cord.record_index === record.recordIndex
      );

    if (!candidateCords.length) {
      skippedRecords.push({
        quipuId,
        khId,
        reason: "No se encontraron cuerdas.",
      });

      continue;
    }

    try {
      const result = compareQuipus(
        referenceCords,
        candidateCords,
        {
          referenceBlocks,
        }
      );

     const methods = extractMetrics(result);

evaluatedRecords.push({
  quipuId,
  khId,
  recordIndex: record.recordIndex,
  totalCords: candidateCords.length,

  methods,

  // Guardar las correspondencias de cada método.
  alignments: {
    global: result.sequenceGlobal.alignment,
    positional: result.sequencePositional.alignment,
    attributes: result.sequenceAttributes.alignment,
  },

        topology: {
          mainCords: result.topology.candidate.mainCords,
          totalDescendants:
            result.topology.candidate.totalDescendants,
          maxDepth: result.topology.candidate.maxDepth,
          cyclesDetected:
            result.topology.candidate.cyclesDetected,
          differences: result.topology.differences,
        },

        groups: {
          available: result.groups.available,
          referenceGroupCount:
            result.groups.referenceGroupCount ?? null,
          candidateGroupCount:
            result.groups.candidateGroupCount ?? null,
          normalizedCost:
            result.groups.sizeComparison?.normalizedCost ?? null,
        },
      });
    } catch (error) {
      skippedRecords.push({
        quipuId,
        khId,
        reason: error.message,
      });
    }
  }
}

// ========================================
// 4. RESUMEN ESTADÍSTICO
// ========================================

const summary = {
  global: summarizeMethod(evaluatedRecords, "global"),
  positional: summarizeMethod(evaluatedRecords, "positional"),
  attributes: summarizeMethod(evaluatedRecords, "attributes"),
};

// ========================================
// 5. DISTRIBUCIÓN DE RESULTADOS
// ========================================

function coverageDistribution(records, method) {
  const ranges = {
    "0-20%": 0,
    "20-40%": 0,
    "40-60%": 0,
    "60-80%": 0,
    "80-100%": 0,
  };

  for (const record of records) {
    const value =
      record.methods[method].bilateralCoverage;

    if (value == null) continue;

    if (value <= 0.2) ranges["0-20%"]++;
    else if (value <= 0.4) ranges["20-40%"]++;
    else if (value <= 0.6) ranges["40-60%"]++;
    else if (value <= 0.8) ranges["60-80%"]++;
    else ranges["80-100%"]++;
  }

  return ranges;
}

const distributions = {
  global: coverageDistribution(evaluatedRecords, "global"),
  positional: coverageDistribution(evaluatedRecords, "positional"),
  attributes: coverageDistribution(evaluatedRecords, "attributes"),
};

// ========================================
// 6. COINCIDENCIA ENTRE MÉTODOS
// ========================================

const agreement = {
  allThreeSameCoverage: 0,
  globalAndPositionalSameCoverage: 0,
  globalAndAttributesSameCoverage: 0,
  positionalAndAttributesSameCoverage: 0,
};

for (const record of evaluatedRecords) {
  const global =
    record.methods.global.bilateralCoverage;

  const positional =
    record.methods.positional.bilateralCoverage;

  const attributes =
    record.methods.attributes.bilateralCoverage;

  if (
    global != null &&
    positional != null &&
    attributes != null &&
    global === positional &&
    positional === attributes
  ) {
    agreement.allThreeSameCoverage++;
  }

  if (global != null && global === positional) {
    agreement.globalAndPositionalSameCoverage++;
  }

  if (global != null && global === attributes) {
    agreement.globalAndAttributesSameCoverage++;
  }

  if (positional != null && positional === attributes) {
    agreement.positionalAndAttributesSameCoverage++;
  }
}

// ========================================
// 7. GENERACIÓN DEL INFORME
// ========================================

const report = {
  generatedAt: new Date().toISOString(),

  reference: {
    id: reference.reference_id,
    name: reference.name,
    mainCords: referenceCords.filter(
      (cord) =>
        cord.parent_cord_id == null &&
        Math.abs(Number(cord.okr_level)) === 1
    ).length,
    totalCords: referenceCords.length,
  },

  corpus: {
    quipusFound: quipuEntries.length,
    recordsFound: quipuEntries.reduce(
      (sum, [, records]) => sum + records.length,
      0
    ),
    recordsEvaluated: evaluatedRecords.length,
    recordsSkipped: skippedRecords.length,
  },

  summary,
  distributions,
  agreement,

  records: evaluatedRecords,
  skippedRecords,
};

// ========================================
// 8. GUARDAR RESULTADO
// ========================================

const outputDirectory = "reports";

fs.mkdirSync(outputDirectory, {
  recursive: true,
});

const outputPath = path.join(
  outputDirectory,
  "corpus_evaluation.json"
);

fs.writeFileSync(
  outputPath,
  JSON.stringify(report, null, 2),
  "utf8"
);

// ========================================
// 9. RESULTADO EN CONSOLA
// ========================================

console.log("\n========== RESUMEN ==========");

console.log("Registros encontrados:", report.corpus.recordsFound);
console.log("Registros evaluados:", report.corpus.recordsEvaluated);
console.log("Registros omitidos:", report.corpus.recordsSkipped);

console.log("\nMÉTODO GLOBAL");
console.log(summary.global);

console.log("\nMÉTODO POSICIONAL");
console.log(summary.positional);

console.log("\nMÉTODO POR ATRIBUTOS");
console.log(summary.attributes);

console.log("\nDISTRIBUCIÓN DE COBERTURA");
console.log(distributions);

console.log("\nCOINCIDENCIA ENTRE MÉTODOS");
console.log(agreement);

console.log("\nInforme guardado en:", outputPath);
console.log("\n========== FIN DE EVALUACIÓN ==========");
