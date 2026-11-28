
import fs from "node:fs";

const report = JSON.parse(
  fs.readFileSync("reports/disagreement_analysis.json", "utf8")
);

const quipusData = JSON.parse(
  fs.readFileSync("public/quipus.json", "utf8")
);

const reference = JSON.parse(
  fs.readFileSync("public/huanuco_reference.json", "utf8")
);

// Registro que estamos investigando.
const target = report.mostDisputedRecords.find(
  (item) => item.khId === "KH0237"
);

if (!target) {
  throw new Error("No se encontró KH0237 en el informe.");
}

const records =
  quipusData.reconstructions[target.quipuId] ?? [];

const record = records.find(
  (item) => item.khId === target.khId
);

if (!record) {
  throw new Error("No se encontró el registro KH0237.");
}

const allCords =
  quipusData.quipus[target.quipuId] ?? [];

const candidateCords = record.cords ??
  allCords.filter(
    (cord) => cord.record_index === record.recordIndex
  );

// Índices para recuperar los atributos originales.
const referenceById = new Map(
  reference.cords.map((cord) => [
    String(cord.cord_id),
    cord,
  ])
);

const candidateById = new Map(
  candidateCords.map((cord) => [
    String(cord.cord_id),
    cord,
  ])
);

function inspectPairs(method) {
  return target.pairs[method].slice(0, 12).map((pair) => {
    const a = referenceById.get(pair.referenceCordId);
    const b = candidateById.get(pair.candidateCordId);

    return {
      referenceId: pair.referenceCordId,
      referenceOrder: a?.recorded_order,
      referenceColor: a?.color_pattern,
      referenceValue: a?.total_value,

      candidateId: pair.candidateCordId,
      candidateOrder: b?.recorded_order,
      candidateColor: b?.color_pattern,
      candidateValue: b?.total_value,

      candidateColorStatus: b?.color_status,
      candidateValueStatus: b?.value_status,
    };
  });
}

console.log("\n========== INSPECCIÓN KH0237 ==========");
console.log("Quipu:", target.quipuId);
console.log("Registro:", target.khId);
console.log("Cuerdas candidatas:", candidateCords.length);

for (const method of ["global", "positional", "attributes"]) {
  console.log(`\n========== MÉTODO ${method.toUpperCase()} ==========`);

  console.table(inspectPairs(method));
}

console.log("\n========== FIN DE INSPECCIÓN ==========");
