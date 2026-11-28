
import fs from "node:fs";

const corpus = JSON.parse(
  fs.readFileSync("public/quipus.json", "utf8")
);

// ========================================
// FUNCIONES AUXILIARES
// ========================================

function countStatuses(cords, field) {
  const distribution = {};

  for (const cord of cords) {
    const status = cord[field] ?? "not_specified";

    distribution[status] = (distribution[status] ?? 0) + 1;
  }

  return distribution;
}

function sumValues(cords) {
  return cords
    .filter(cord =>
      cord.total_value != null &&
      Number.isFinite(Number(cord.total_value))
    )
    .reduce((sum, cord) => sum + Number(cord.total_value), 0);
}

function countAvailableValues(cords) {
  return cords.filter(
    cord => cord.value_status === "available"
  ).length;
}

// ========================================
// CONSTRUIR PERFIL DE UN REGISTRO KH
// ========================================

function buildProfile(cords) {
  const childrenByParent = new Map();

  for (const cord of cords) {
    if (cord.parent_cord_id == null) continue;

    const parentId = String(cord.parent_cord_id);

    if (!childrenByParent.has(parentId)) {
      childrenByParent.set(parentId, []);
    }

    childrenByParent.get(parentId).push(cord);
  }

  // Identificar cuerdas principales
  const roots = cords.filter(cord =>
    cord.parent_cord_id == null &&
    Math.abs(Number(cord.okr_level)) === 1
  );

  const distribution = {};
  const colors = new Set();

  let totalDescendants = 0;
  let maxDepth = 0;
  let cyclesDetected = 0;

  function visit(cord, depth, path = new Set()) {
    const id = String(cord.cord_id);

    if (path.has(id)) {
      return { descendants: 0, cycle: true };
    }

    const nextPath = new Set(path);
    nextPath.add(id);

    const children = childrenByParent.get(id) ?? [];

    let descendants = children.length;
    let cycle = false;

    if (children.length) {
      maxDepth = Math.max(maxDepth, depth + 1);
    }

    for (const child of children) {
      const result = visit(child, depth + 1, nextPath);

      descendants += result.descendants;
      cycle ||= result.cycle;
    }

    return { descendants, cycle };
  }

  for (const root of roots) {
    const directChildren =
      childrenByParent.get(String(root.cord_id)) ?? [];

    distribution[directChildren.length] =
      (distribution[directChildren.length] ?? 0) + 1;

    const result = visit(root, 0);

    totalDescendants += result.descendants;

    if (result.cycle) {
      cyclesDetected++;
    }

    if (root.color_pattern) {
      colors.add(root.color_pattern);
    }
  }

  // ========================================
  // ESTADOS DE TODAS LAS CUERDAS
  // ========================================

  const colorStatus = countStatuses(cords, "color_status");
  const valueStatus = countStatuses(cords, "value_status");

  // Estados exclusivos de las cuerdas principales
  const mainColorStatus = countStatuses(roots, "color_status");
  const mainValueStatus = countStatuses(roots, "value_status");

  // ========================================
  // VALORES DE CUERDAS PRINCIPALES
  // ========================================

  const values = roots
    .filter(cord =>
      cord.total_value != null &&
      Number.isFinite(Number(cord.total_value))
    )
    .map(cord => Number(cord.total_value));

  return {
    // Estructura
    totalCords: cords.length,
    mainCords: roots.length,
    totalDescendants,
    directChildrenDistribution: distribution,
    maxDepth,
    cyclesDetected,

    // Colores
    colors: [...colors],
    colorStatus,
    mainColorStatus,

    // Valores
    valueStatus,
    mainValueStatus,

    // Disponibilidad de valores en todas las cuerdas
    allCordsAvailableValues: countAvailableValues(cords),
    allCordsTotalValue: sumValues(cords),

    // Disponibilidad de valores en cuerdas principales
    availableValues: values.length,
    missingValues: roots.length - values.length,
    totalValue: values.reduce((sum, value) => sum + value, 0)
  };
}

// ========================================
// GENERAR PERFILES DEL CORPUS
// ========================================

const profiles = [];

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
      ...buildProfile(cords)
    });
  }
}

// ========================================
// VALIDAR KH0002
// ========================================

console.log("\n=== VALIDACIÓN KH0002 ===");

const kh0002 = profiles.find(
  profile => profile.khId === "KH0002"
);

console.log(kh0002 ?? "KH0002 no encontrado");

// ========================================
// RESUMEN DEL CORPUS
// ========================================

console.log("\n=== RESUMEN DEL CORPUS ===");

console.log({
  quipus: Object.keys(corpus.quipus).length,
  khRecords: profiles.length,
  profilesWithoutMainCords: profiles.filter(
    profile => profile.mainCords === 0
  ).length
});

// ========================================
// AUDITORÍA GLOBAL DE ESTADOS
// ========================================

const globalColorStatus = {};
const globalValueStatus = {};

for (const profile of profiles) {
  for (const [status, count] of Object.entries(profile.colorStatus)) {
    globalColorStatus[status] =
      (globalColorStatus[status] ?? 0) + count;
  }

  for (const [status, count] of Object.entries(profile.valueStatus)) {
    globalValueStatus[status] =
      (globalValueStatus[status] ?? 0) + count;
  }
}

console.log("\n=== ESTADOS GLOBALES DEL CORPUS ===");

console.log({
  colorStatus: globalColorStatus,
  valueStatus: globalValueStatus
});

// ========================================
// MOSTRAR PRIMEROS 5 PERFILES
// ========================================

console.log("\n=== PRIMEROS 5 PERFILES ===");

console.table(profiles.slice(0, 5));

// ========================================
// AUDITORÍA DEL CORPUS
// ========================================

const declaredRecords = Object.values(corpus.reconstructions).flat();

const recordsWithoutCords = [];

for (const [quipuId, records] of Object.entries(corpus.reconstructions)) {
  for (const record of records) {
    const cords = (corpus.quipus[quipuId] ?? []).filter(
      cord => cord.record_index === record.recordIndex
    );

    if (!cords.length) {
      recordsWithoutCords.push({
        quipuId,
        khId: record.khId,
        recordIndex: record.recordIndex
      });
    }
  }
}

const quipusWithoutReconstructions = Object.keys(corpus.quipus)
  .filter(id => !corpus.reconstructions[id]?.length);

console.log("\n=== AUDITORÍA DEL CORPUS ===");

console.log({
  totalQuipus: Object.keys(corpus.quipus).length,
  totalDeclaredRecords: declaredRecords.length,
  processedProfiles: profiles.length,
  recordsWithoutCords: recordsWithoutCords.length,
  quipusWithoutReconstructions: quipusWithoutReconstructions.length
});

console.log("\nRegistros sin cuerdas:");
console.table(recordsWithoutCords.slice(0, 10));

console.log("\nQuipus sin reconstrucciones:");
console.log(quipusWithoutReconstructions);

// ========================================
// GUARDAR PERFILES
// ========================================

fs.writeFileSync(
  "public/corpus_profiles.json",
  JSON.stringify(profiles, null, 2),
  "utf8"
);

console.log("\nArchivo generado: public/corpus_profiles.json");
