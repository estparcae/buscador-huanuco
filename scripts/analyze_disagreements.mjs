
import fs from "node:fs";

const report = JSON.parse(
  fs.readFileSync("reports/corpus_evaluation.json", "utf8")
);

function getPairs(alignment = []) {
  return alignment
    .filter(
      (item) =>
        item.referenceCordId != null &&
        item.candidateCordId != null
    )
    .map((item) => ({
      referenceCordId: String(item.referenceCordId),
      candidateCordId: String(item.candidateCordId),
    }));
}

function pairKey(pair) {
  return `${pair.referenceCordId}::${pair.candidateCordId}`;
}

function comparePairSets(a, b) {
  const setA = new Set(a.map(pairKey));
  const setB = new Set(b.map(pairKey));

  const common = [...setA].filter((key) => setB.has(key));

  return {
    pairsA: setA.size,
    pairsB: setB.size,
    commonPairs: common.length,
    onlyA: setA.size - common.length,
    onlyB: setB.size - common.length,
  };
}

const results = [];

for (const record of report.records) {
  const global = getPairs(record.alignments.global);
  const positional = getPairs(record.alignments.positional);
  const attributes = getPairs(record.alignments.attributes);

  const gp = comparePairSets(global, positional);
  const ga = comparePairSets(global, attributes);
  const pa = comparePairSets(positional, attributes);

  const allSets = [
    new Set(global.map(pairKey)),
    new Set(positional.map(pairKey)),
    new Set(attributes.map(pairKey)),
  ];

  const commonAll = [...allSets[0]].filter(
    (key) => allSets[1].has(key) && allSets[2].has(key)
  ).length;

  const totalDistinctPairs = new Set([
    ...allSets[0],
    ...allSets[1],
    ...allSets[2],
  ]).size;

  const disagreementScore =
    (gp.onlyA + gp.onlyB) +
    (ga.onlyA + ga.onlyB) +
    (pa.onlyA + pa.onlyB);

  results.push({
    quipuId: record.quipuId,
    khId: record.khId,

    globalPairs: global.length,
    positionalPairs: positional.length,
    attributePairs: attributes.length,

    commonAll,
    totalDistinctPairs,
    disagreementScore,

    comparisons: {
      globalVsPositional: gp,
      globalVsAttributes: ga,
      positionalVsAttributes: pa,
    },

    pairs: {
      global,
      positional,
      attributes,
    },
  });
}

results.sort(
  (a, b) => b.disagreementScore - a.disagreementScore
);

const summary = {
  recordsAnalyzed: results.length,

  recordsWithThreeWayAgreement: results.filter(
    (item) =>
      item.disagreementScore === 0
  ).length,

  recordsWithDisagreements: results.filter(
    (item) =>
      item.disagreementScore > 0
  ).length,

  averageDisagreementScore:
    results.reduce(
      (sum, item) => sum + item.disagreementScore,
      0
    ) / (results.length || 1),
};

const output = {
  generatedAt: new Date().toISOString(),
  summary,
  mostDisputedRecords: results.slice(0, 20),
  allRecords: results,
};

fs.mkdirSync("reports", { recursive: true });

fs.writeFileSync(
  "reports/disagreement_analysis.json",
  JSON.stringify(output, null, 2),
  "utf8"
);

console.log("\n========== ANÁLISIS DE DISCREPANCIAS ==========");
console.log(summary);

console.log("\n20 REGISTROS CON MAYOR DISCREPANCIA");

console.table(
  results.slice(0, 20).map((item) => ({
    quipu: item.quipuId,
    KH: item.khId,
    global: item.globalPairs,
    positional: item.positionalPairs,
    attributes: item.attributePairs,
    parejasEnComun: item.commonAll,
    discrepancia: item.disagreementScore,
  }))
);

console.log(
  "\nInforme guardado en reports/disagreement_analysis.json"
);
console.log("\n========== FIN DEL ANÁLISIS ==========");
