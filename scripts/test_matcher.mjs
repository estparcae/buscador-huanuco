import fs from "node:fs";
import { compareQuipus } from "../src/patternMatcher.js";

// Cargar los datos del corpus
const corpus = JSON.parse(
  fs.readFileSync("public/quipus.json", "utf8")
);

// Cargar nuestra reconstrucción de Huánuco
const huanuco = JSON.parse(
  fs.readFileSync("public/huanuco_reference.json", "utf8")
);

// Buscar el primer registro KH disponible
let candidateCords = [];
let selectedQuipu = null;
let selectedKH = null;

for (const [quipuId, records] of Object.entries(corpus.reconstructions)) {
  for (const record of records) {
    const cords = corpus.quipus[quipuId]?.filter(
      cord => cord.record_index === record.recordIndex
    );

    if (cords?.length) {
      candidateCords = cords;
      selectedQuipu = quipuId;
      selectedKH = record.khId;
      break;
    }
  }

  if (candidateCords.length) break;
}

// Ejecutar comparación
const result = compareQuipus(huanuco.cords, candidateCords);

console.log("=== PRUEBA DEL COMPARADOR ===");
console.log("Referencia: Huánuco");
console.log("Quipu:", selectedQuipu);
console.log("Registro KH:", selectedKH);
console.log("Cordones de referencia:", huanuco.cords.length);
console.log("Cordones del candidato:", candidateCords.length);
console.log("Resultado:", result);

function showGroups(name, cords) {
  const groups = {};

  for (const cord of cords) {
    const key = cord.okr_group_id ?? "Sin grupo";

    if (!groups[key]) {
      groups[key] = {
        main: 0,
        subsidiaries: 0
      };
    }

    if (cord.parent_cord_id == null) {
      groups[key].main++;
    } else {
      groups[key].subsidiaries++;
    }
  }

  console.log(`\n=== GRUPOS DE ${name} ===`);
  console.table(groups);
}

showGroups("HUÁNUCO", huanuco.cords);
showGroups("KH0002", candidateCords);

function showRelationships(name, cords) {
  console.log(`\n=== RELACIONES PADRE-HIJO: ${name} ===`);

  const mainCords = cords.filter(c => c.parent_cord_id == null);
  const children = cords.filter(c => c.parent_cord_id != null);

  console.log("Cordones principales:", mainCords.length);
  console.log("Cordones subsidiarios:", children.length);

  for (const child of children) {
    const parent = cords.find(
      c => String(c.cord_id) === String(child.parent_cord_id)
    );

    console.log({
      subsidiary: child.cord_id,
      parent: parent?.cord_id ?? "No encontrado",
      parentOrder: parent?.recorded_order ?? null,
      childOrder: child.recorded_order
    });
  }
}

showRelationships("HUÁNUCO", huanuco.cords);
showRelationships("KH0002", candidateCords);

function showCordTree(name, cords) {
  console.log(`\n=== ÁRBOL DE CORDONES: ${name} ===`);

  const mainCords = cords
    .filter(c => c.parent_cord_id == null)
    .sort((a, b) =>
      Number(a.recorded_order) - Number(b.recorded_order)
    );

  for (const main of mainCords) {
    const children = cords.filter(
      c => String(c.parent_cord_id) === String(main.cord_id)
    );

    console.log(
      `Principal ${main.recorded_order} | ID: ${main.cord_id} | ` +
      `Grupo: ${main.okr_group_id ?? "Sin grupo"} | ` +
      `Subsidiarios: ${children.length}`
    );

    for (const child of children) {
      console.log(
        `   └── Subsidiario ${child.recorded_order} | ` +
        `ID: ${child.cord_id}`
      );
    }
  }
}

showCordTree("HUÁNUCO", huanuco.cords);
showCordTree("KH0002", candidateCords);

console.log("\n=== ESTRUCTURA DE HUÁNUCO ===");

console.log("Propiedades:", Object.keys(huanuco));

console.log(
  "Bloques:",
  JSON.stringify(huanuco.blocks, null, 2)
);

function summarizeCords(cords) {
  const main = cords.filter(c => c.parent_cord_id == null);

  const children = cords.filter(c => c.parent_cord_id != null);

  const values = main
    .map(c => Number(c.total_value))
    .filter((v, i) =>
      main[i].total_value != null && Number.isFinite(v)
    );

  const colors = main
    .filter(c => c.color_pattern)
    .map(c => c.color_pattern);

  return {
    mainCords: main.length,
    subsidiaries: children.length,
    valuesAvailable: values.length,
    totalValue: values.reduce((sum, v) => sum + v, 0),
    colorsAvailable: colors.length,
    colors: [...new Set(colors)]
  };
}

// Resumen de los bloques de Huánuco
console.log("\n=== RESUMEN DE BLOQUES HUÁNUCO ===");

for (const block of huanuco.blocks) {
  const mainCords = huanuco.cords.filter(c => {
    const order = Number(c.recorded_order);

    return order >= block.start_order &&
           order <= block.end_order &&
           c.parent_cord_id == null;
  });

  const mainIds = new Set(
    mainCords.map(c => String(c.cord_id))
  );

  const children = huanuco.cords.filter(c =>
    c.parent_cord_id != null &&
    mainIds.has(String(c.parent_cord_id))
  );

  console.log(
    block.name,
    summarizeCords([...mainCords, ...children])
  );
}for (const block of huanuco.blocks) {
  const mainCords = huanuco.cords.filter(c => {
    const order = Number(c.recorded_order);

    return order >= block.start_order &&
           order <= block.end_order &&
           c.parent_cord_id == null;
  });

  const mainIds = new Set(
    mainCords.map(c => String(c.cord_id))
  );

  const children = huanuco.cords.filter(c =>
    c.parent_cord_id != null &&
    mainIds.has(String(c.parent_cord_id))
  );

  console.log(
    block.name,
    summarizeCords([...mainCords, ...children])
  );
}

// Resumen de grupos principales del KH
console.log("\n=== RESUMEN DE GRUPOS KH0002 ===");

const groups = new Map();

for (const cord of candidateCords) {
  if (cord.parent_cord_id != null) continue;

  const groupId = cord.okr_group_id ?? "Sin grupo";

  if (!groups.has(groupId)) groups.set(groupId, []);

  groups.get(groupId).push(cord);
}

for (const [groupId, mainCords] of groups) {
  const mainIds = new Set(mainCords.map(c => String(c.cord_id)));

  const children = candidateCords.filter(c =>
    c.parent_cord_id != null &&
    mainIds.has(String(c.parent_cord_id))
  );

  console.log(
    "Grupo:",
    groupId,
    summarizeCords([...mainCords, ...children])
  );
}


function getStructuralSignature(mainCords, allCords) {
  const distribution = {};

  for (const main of mainCords) {
    const children = allCords.filter(
      cord =>
        String(cord.parent_cord_id) === String(main.cord_id)
    );

    const count = children.length;
    distribution[count] = (distribution[count] ?? 0) + 1;
  }

  return {
    mainCords: mainCords.length,
    subsidiaryDistribution: distribution,
    totalSubsidiaries: Object.entries(distribution)
  .reduce(
    (sum, [childrenPerMain, mainCount]) =>
      sum + Number(childrenPerMain) * mainCount,
    0
  )
  };
}

console.log("\n=== HUELLA ESTRUCTURAL DE HUÁNUCO ===");

for (const block of huanuco.blocks) {
  const mainCords = huanuco.cords.filter(cord => {
    const order = Number(cord.recorded_order);

    return cord.parent_cord_id == null &&
      order >= block.start_order &&
      order <= block.end_order;
  });

  console.log(
    block.name,
    getStructuralSignature(mainCords, huanuco.cords)
  );
}

console.log("\n=== HUELLA ESTRUCTURAL DE KH0002 ===");

const mainGroups = new Map();

for (const cord of candidateCords) {
  if (cord.parent_cord_id != null) continue;

  const group = cord.okr_group_id ?? "Sin grupo";

  if (!mainGroups.has(group)) {
    mainGroups.set(group, []);
  }

  mainGroups.get(group).push(cord);
}

for (const [group, mainCords] of mainGroups) {
  console.log(
    `Grupo ${group}`,
    getStructuralSignature(mainCords, candidateCords)
  );
}



console.log("\n=== CONEXIONES ANIDADAS DE KH0002 ===");

const nestedCordMap = new Map(
  candidateCords.map(c => [String(c.cord_id), c])
);

for (const cord of candidateCords) {
  if (cord.parent_cord_id == null) continue;

  const parent = nestedCordMap.get(
    String(cord.parent_cord_id)
  );

  if (parent?.parent_cord_id != null) {
    console.log({
      cordon: cord.cord_id,
      padre: parent.cord_id,
      abuelo: parent.parent_cord_id
    });
  }
}



console.log("\n=== PROFUNDIDAD ESTRUCTURAL DE KH0002 ===");

function getDepth(cord, cordMap) {
  let depth = 0;
  let current = cord;
  const visited = new Set();

  while (current?.parent_cord_id != null) {
    const id = String(current.cord_id);

    if (visited.has(id)) {
      return "Ciclo detectado";
    }

    visited.add(id);
    depth++;

    current = cordMap.get(
      String(current.parent_cord_id)
    );

    if (!current) {
      return "Padre no encontrado";
    }
  }

  return depth;
}

const cordMap = new Map(
  candidateCords.map(c => [String(c.cord_id), c])
);

for (const cord of candidateCords) {
  console.log({
    cordon: cord.cord_id,
    padre: cord.parent_cord_id,
    profundidad: getDepth(cord, cordMap)
  });
}


function buildTreeSummaryV2(cords) {
  const byId = new Map(
    cords.map(c => [String(c.cord_id), c])
  );

  const childrenByParent = new Map();

  for (const cord of cords) {
    if (cord.parent_cord_id == null) continue;

    const parentId = String(cord.parent_cord_id);

    if (!childrenByParent.has(parentId)) {
      childrenByParent.set(parentId, []);
    }

    childrenByParent.get(parentId).push(cord);
  }

  const roots = cords.filter(c => c.parent_cord_id == null);
  const depthDistribution = {};
  const directChildrenDistribution = {};
  let descendants = 0;
  let maxDepth = 0;
  let cycles = 0;

  function visit(parent, depth, path) {
    const children =
      childrenByParent.get(String(parent.cord_id)) ?? [];

    for (const child of children) {
      const childId = String(child.cord_id);

      if (path.has(childId)) {
        cycles++;
        continue;
      }

      descendants++;
      depthDistribution[depth] =
        (depthDistribution[depth] ?? 0) + 1;

      maxDepth = Math.max(maxDepth, depth);

      const nextPath = new Set(path);
      nextPath.add(childId);

      visit(child, depth + 1, nextPath);
    }
  }

  for (const root of roots) {
    const directCount =
      (childrenByParent.get(String(root.cord_id)) ?? []).length;

    directChildrenDistribution[directCount] =
      (directChildrenDistribution[directCount] ?? 0) + 1;

    visit(root, 1, new Set([String(root.cord_id)]));
  }

  return {
    totalCords: cords.length,
    mainCords: roots.length,
    descendants,
    depthDistribution,
    directChildrenDistribution,
    maxDepth,
    unreachable: cords.length - roots.length - descendants,
    cycles
  };
}

console.log("\n=== ÁRBOL COMPLETO HUÁNUCO ===");
console.log(buildTreeSummaryV2(huanuco.cords));

console.log("\n=== ÁRBOL COMPLETO KH0002 ===");
console.log(buildTreeSummaryV2(candidateCords));

function compareTopology(referenceCords, candidateCords) {
  function getTopology(cords) {
    const childrenByParent = new Map();

    for (const cord of cords) {
      if (cord.parent_cord_id == null) continue;

      const parentId = String(cord.parent_cord_id);

      if (!childrenByParent.has(parentId)) {
        childrenByParent.set(parentId, []);
      }

      childrenByParent.get(parentId).push(cord);
    }

    const roots = cords.filter(c => c.parent_cord_id == null);
    const distribution = {};
    let totalDescendants = 0;
    let maxDepth = 0;

    function visit(parent, depth) {
      const children =
        childrenByParent.get(String(parent.cord_id)) ?? [];

      for (const child of children) {
        totalDescendants++;
        maxDepth = Math.max(maxDepth, depth);

        visit(child, depth + 1);
      }
    }

    for (const root of roots) {
      const count =
        (childrenByParent.get(String(root.cord_id)) ?? []).length;

      distribution[count] = (distribution[count] ?? 0) + 1;
      visit(root, 1);
    }

    return {
      mainCords: roots.length,
      totalDescendants,
      directChildrenDistribution: distribution,
      maxDepth
    };
  }

  const reference = getTopology(referenceCords);
  const candidate = getTopology(candidateCords);

  return { reference, candidate };
}

console.log("\n=== COMPARACIÓN DE TOPOLOGÍA ===");
console.log(
  compareTopology(huanuco.cords, candidateCords)
);

function getCordTopology(cords) {
  const childrenByParent = new Map();

  for (const cord of cords) {
    if (cord.parent_cord_id == null) continue;

    const parentId = String(cord.parent_cord_id);

    if (!childrenByParent.has(parentId)) {
      childrenByParent.set(parentId, []);
    }

    childrenByParent.get(parentId).push(cord);
  }

  const roots = cords.filter(c => c.parent_cord_id == null);

  function analyzeCord(cord, depth = 0, path = new Set()) {
    const cordId = String(cord.cord_id);

    if (path.has(cordId)) {
      return {
        totalDescendants: 0,
        maxDepth: depth,
        cycleDetected: true
      };
    }

    const nextPath = new Set(path);
    nextPath.add(cordId);

    const children =
      childrenByParent.get(cordId) ?? [];

    let totalDescendants = children.length;
    let maxDepth = children.length ? depth + 1 : depth;
    let cycleDetected = false;

    for (const child of children) {
      const result = analyzeCord(
        child,
        depth + 1,
        nextPath
      );

      totalDescendants += result.totalDescendants;
      maxDepth = Math.max(maxDepth, result.maxDepth);
      cycleDetected ||= result.cycleDetected;
    }

    return {
      totalDescendants,
      maxDepth,
      cycleDetected
    };
  }

  return roots.map(cord => {
    const directChildren =
      childrenByParent.get(String(cord.cord_id)) ?? [];

    const details = analyzeCord(cord);

    return {
      cord_id: cord.cord_id,
      recorded_order: cord.recorded_order,
      directChildren: directChildren.length,
      totalDescendants: details.totalDescendants,
      maxDepth: details.maxDepth,
      cycleDetected: details.cycleDetected
    };
  });
}

console.log("\n=== DETALLE TOPOLOGÍA HUÁNUCO ===");
console.table(getCordTopology(huanuco.cords));

console.log("\n=== DETALLE TOPOLOGÍA KH0002 ===");
console.table(getCordTopology(candidateCords));

function buildTopologySignature(cords) {
  const details = getCordTopology(cords);

  const directChildren = {};
  const depthDistribution = {};
  let rootsWithNestedDescendants = 0;

  for (const cord of details) {
    const children = cord.directChildren;

    directChildren[children] =
      (directChildren[children] ?? 0) + 1;

    if (cord.maxDepth > 1) {
      rootsWithNestedDescendants++;
    }

    if (cord.maxDepth > 0) {
      depthDistribution[cord.maxDepth] =
        (depthDistribution[cord.maxDepth] ?? 0) + 1;
    }
  }

  return {
    mainCords: details.length,
    directChildrenDistribution: directChildren,
    rootsWithNestedDescendants,
    depthDistribution,
    totalDescendants: details.reduce(
      (sum, cord) => sum + cord.totalDescendants,
      0
    )
  };
}

console.log("\n=== FIRMA TOPOLÓGICA HUÁNUCO ===");
console.log(buildTopologySignature(huanuco.cords));

console.log("\n=== FIRMA TOPOLÓGICA KH0002 ===");
console.log(buildTopologySignature(candidateCords));

function inspectGroups(cords) {
  const childrenByParent = new Map();

  for (const cord of cords) {
    if (cord.parent_cord_id == null) continue;

    const parentId = String(cord.parent_cord_id);

    if (!childrenByParent.has(parentId)) {
      childrenByParent.set(parentId, []);
    }

    childrenByParent.get(parentId).push(cord);
  }

  const roots = cords.filter(c => c.parent_cord_id == null);
  const groups = new Map();

  for (const root of roots) {
    const groupId = root.okr_group_id ?? "SIN_GRUPO";

    if (!groups.has(groupId)) {
      groups.set(groupId, []);
    }

    groups.get(groupId).push(root);
  }

  function analyzeTree(cord, depth = 0) {
    const children =
      childrenByParent.get(String(cord.cord_id)) ?? [];

    let descendants = children.length;
    let maxDepth = children.length ? depth + 1 : depth;

    for (const child of children) {
      const result = analyzeTree(child, depth + 1);
      descendants += result.descendants;
      maxDepth = Math.max(maxDepth, result.maxDepth);
    }

    return { descendants, maxDepth };
  }

  return [...groups.entries()].map(([groupId, groupRoots]) => {
    const distribution = {};
    let totalDescendants = 0;
    let maxDepth = 0;

    for (const root of groupRoots) {
      const directCount =
        (childrenByParent.get(String(root.cord_id)) ?? []).length;

      distribution[directCount] =
        (distribution[directCount] ?? 0) + 1;

      const result = analyzeTree(root);
      totalDescendants += result.descendants;
      maxDepth = Math.max(maxDepth, result.maxDepth);
    }

    return {
      groupId,
      mainCords: groupRoots.length,
      totalDescendants,
      directChildrenDistribution: JSON.stringify(distribution),
      maxDepth
    };
  });
}

console.log("\n=== GRUPOS DE KH0002 ===");
console.table(inspectGroups(candidateCords));

function inspectHuanucoBlocks() {
  return huanuco.blocks.map(block => {
    const mainCords = huanuco.cords.filter(cord =>
      cord.parent_cord_id == null &&
     cord.recorded_order >= block.start_order &&
cord.recorded_order <= block.end_order
    );

    const mainIds = new Set(
      mainCords.map(cord => String(cord.cord_id))
    );

    const children = huanuco.cords.filter(cord =>
      cord.parent_cord_id != null &&
      mainIds.has(String(cord.parent_cord_id))
    );

    const allCords = [...mainCords, ...children];

    const colors = [...new Set(
      mainCords
        .map(cord => cord.color_pattern)
        .filter(Boolean)
    )];

    const values = mainCords
      .map(cord => Number(cord.total_value))
      .filter(Number.isFinite);

    return {
      block: block.id,
      name: block.name,
      classification: block.classification,
      mainCords: mainCords.length,
      subsidiaries: children.length,
      colors: colors.join(", "),
      totalValue: values.reduce((sum, value) => sum + value, 0),
      missingValues: mainCords.length - values.length
    };
  });
}

console.log("\n=== PERFIL DE BLOQUES HUÁNUCO ===");
console.table(inspectHuanucoBlocks());

console.log("\n=== ESTRUCTURA REAL DE UN BLOQUE ===");
console.log(JSON.stringify(huanuco.blocks[0], null, 2));