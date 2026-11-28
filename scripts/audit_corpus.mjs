
import fs from "node:fs";

const corpus = JSON.parse(
  fs.readFileSync("public/quipus.json", "utf8")
);

function auditHierarchy(cords) {
  const byId = new Map();
  const duplicateIds = [];

  for (const cord of cords) {
    const id = String(cord.cord_id);

    if (byId.has(id)) {
      duplicateIds.push(id);
    } else {
      byId.set(id, cord);
    }
  }

  const missingParents = [];
  const childrenByParent = new Map();

  for (const cord of cords) {
    if (cord.parent_cord_id == null) continue;

    const parentId = String(cord.parent_cord_id);

    if (!byId.has(parentId)) {
      missingParents.push({
        cordId: cord.cord_id,
        parentId
      });
      continue;
    }

    if (!childrenByParent.has(parentId)) {
      childrenByParent.set(parentId, []);
    }

    childrenByParent.get(parentId).push(cord);
  }

  // Detectar ciclos recorriendo las relaciones padre-hijo
  const states = new Map();
  const cycleIds = new Set();

  function detectCycle(id, path = []) {
    const state = states.get(id) ?? 0;

    if (state === 1) {
      const start = path.indexOf(id);

      if (start !== -1) {
        path.slice(start).forEach(item => cycleIds.add(item));
      }

      return;
    }

    if (state === 2) return;

    states.set(id, 1);

    const children = childrenByParent.get(id) ?? [];

    for (const child of children) {
      detectCycle(String(child.cord_id), [...path, id]);
    }

    states.set(id, 2);
  }

  for (const id of byId.keys()) {
    if ((states.get(id) ?? 0) === 0) {
      detectCycle(id);
    }
  }

  // Identificar cuerdas alcanzables desde las raíces
  const roots = cords.filter(cord =>
    cord.parent_cord_id == null
  );

  const reachable = new Set();

  function visit(id) {
    if (reachable.has(id)) return;

    reachable.add(id);

    const children = childrenByParent.get(id) ?? [];

    for (const child of children) {
      visit(String(child.cord_id));
    }
  }

  for (const root of roots) {
    visit(String(root.cord_id));
  }

  return {
    totalCords: cords.length,
    roots: roots.length,
    duplicateIds: duplicateIds.length,
    missingParents: missingParents.length,
    cycles: cycleIds.size,
    unreachable: cords.filter(
      cord => !reachable.has(String(cord.cord_id))
    ).length,
    missingParentDetails: missingParents,
    duplicateIdDetails: duplicateIds,
    cycleDetails: [...cycleIds]
  };
}

// ========================================
// AUDITAR LOS 588 REGISTROS KH
// ========================================

const results = [];

for (const [quipuId, records] of Object.entries(corpus.reconstructions)) {
  for (const record of records) {
    const cords = (corpus.quipus[quipuId] ?? []).filter(
      cord => cord.record_index === record.recordIndex
    );

    if (!cords.length) continue;

    results.push({
      quipuId,
      khId: record.khId,
      recordIndex: record.recordIndex,
      ...auditHierarchy(cords)
    });
  }
}

// ========================================
// RESUMEN GENERAL
// ========================================

console.log("\n=== AUDITORÍA JERÁRQUICA DEL CORPUS ===");

console.log({
  recordsAudited: results.length,
  totalCords: results.reduce(
    (sum, item) => sum + item.totalCords, 0
  ),
  recordsWithDuplicateIds: results.filter(
    item => item.duplicateIds > 0
  ).length,
  recordsWithMissingParents: results.filter(
    item => item.missingParents > 0
  ).length,
  recordsWithCycles: results.filter(
    item => item.cycles > 0
  ).length,
  recordsWithUnreachableCords: results.filter(
    item => item.unreachable > 0
  ).length
});

// ========================================
// MOSTRAR REGISTROS CON ANOMALÍAS
// ========================================

const anomalies = results.filter(item =>
  item.duplicateIds > 0 ||
  item.missingParents > 0 ||
  item.cycles > 0 ||
  item.unreachable > 0
);

console.log("\n=== REGISTROS CON ANOMALÍAS ===");
console.table(
  anomalies.slice(0, 20).map(item => ({
    quipuId: item.quipuId,
    khId: item.khId,
    totalCords: item.totalCords,
    duplicateIds: item.duplicateIds,
    missingParents: item.missingParents,
    cycles: item.cycles,
    unreachable: item.unreachable
  }))
);

// ========================================
// GUARDAR RESULTADOS
// ========================================

fs.writeFileSync(
  "public/hierarchy_audit.json",
  JSON.stringify(results, null, 2),
  "utf8"
);

console.log("\nArchivo generado: public/hierarchy_audit.json");
