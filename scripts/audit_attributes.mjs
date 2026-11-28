
import fs from "node:fs";

const corpus = JSON.parse(
  fs.readFileSync("public/quipus.json", "utf8")
);

console.log("\n=== ESTRUCTURA DE UNA CUERDA ===");

const sampleCord = Object.values(corpus.quipus)
  .flat()
  .find(cord => cord.total_value != null);

console.log("Campos disponibles:");
console.log(Object.keys(sampleCord));

console.log("\nEjemplo de cuerda:");
console.log(JSON.stringify(sampleCord, null, 2));

const profiles = [];

function auditAttributes(cords) {
  const colorStatus = {};
  const valueStatus = {};

  let colorsAvailable = 0;
  let colorsMissing = 0;
  let valuesAvailable = 0;
  let valuesMissing = 0;
  let invalidValues = 0;

  for (const cord of cords) {
    // Clasificación de colores
    const color = cord.color_pattern;

    if (color == null || String(color).trim() === "") {
      colorsMissing++;
    } else {
      colorsAvailable++;
    }

    const colorState = cord.color_status ?? "not_specified";

    colorStatus[colorState] =
      (colorStatus[colorState] ?? 0) + 1;

    // Clasificación de valores
    const value = cord.total_value;
    const state = cord.value_status ?? "not_specified";

    valueStatus[state] =
      (valueStatus[state] ?? 0) + 1;

    if (value == null || value === "") {
      valuesMissing++;
    } else if (
      !Number.isFinite(Number(value))
    ) {
      invalidValues++;
    } else {
      valuesAvailable++;
    }
  }

  return {
    totalCords: cords.length,
    colorsAvailable,
    colorsMissing,
    colorStatus,
    valuesAvailable,
    valuesMissing,
    invalidValues,
    valueStatus
  };
}

// Auditar cada registro KH independientemente
for (const [quipuId, records] of Object.entries(corpus.reconstructions)) {
  for (const record of records) {
    const cords = (corpus.quipus[quipuId] ?? []).filter(
      cord => cord.record_index === record.recordIndex
    );

    if (!cords.length) continue;

    profiles.push({
      quipuId,
      khId: record.khId,
      recordIndex: record.recordIndex,
      ...auditAttributes(cords)
    });
  }
}

// Consolidar resultados
const totals = {
  recordsAudited: profiles.length,
  totalCords: 0,
  colorsAvailable: 0,
  colorsMissing: 0,
  valuesAvailable: 0,
  valuesMissing: 0,
  invalidValues: 0,
  colorStatus: {},
  valueStatus: {}
};

for (const profile of profiles) {
  totals.totalCords += profile.totalCords;
  totals.colorsAvailable += profile.colorsAvailable;
  totals.colorsMissing += profile.colorsMissing;
  totals.valuesAvailable += profile.valuesAvailable;
  totals.valuesMissing += profile.valuesMissing;
  totals.invalidValues += profile.invalidValues;

  for (const [key, value] of Object.entries(profile.colorStatus)) {
    totals.colorStatus[key] =
      (totals.colorStatus[key] ?? 0) + value;
  }

  for (const [key, value] of Object.entries(profile.valueStatus)) {
    totals.valueStatus[key] =
      (totals.valueStatus[key] ?? 0) + value;
  }
}

console.log("\n=== AUDITORÍA DE COLORES Y VALORES ===");
console.log(totals);

console.log("\n=== PRIMEROS 10 REGISTROS ===");
console.table(profiles.slice(0, 10).map(profile => ({
  khId: profile.khId,
  totalCords: profile.totalCords,
  colorsAvailable: profile.colorsAvailable,
  colorsMissing: profile.colorsMissing,
  valuesAvailable: profile.valuesAvailable,
  valuesMissing: profile.valuesMissing,
  invalidValues: profile.invalidValues
})));

// Registros con datos faltantes o inválidos
const anomalies = profiles.filter(profile =>
  profile.colorsMissing > 0 ||
  profile.valuesMissing > 0 ||
  profile.invalidValues > 0
);

console.log("\n=== REGISTROS CON DATOS INCOMPLETOS ===");
console.log("Total:", anomalies.length);
console.table(anomalies.slice(0, 20).map(profile => ({
  khId: profile.khId,
  colorsMissing: profile.colorsMissing,
  valuesMissing: profile.valuesMissing,
  invalidValues: profile.invalidValues
})));

fs.writeFileSync(
  "public/attributes_audit.json",
  JSON.stringify({
    totals,
    profiles
  }, null, 2),
  "utf8"
);

console.log("\nArchivo generado: public/attributes_audit.json");
