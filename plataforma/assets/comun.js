// Cabecera y pie comunes de la plataforma. Cada página pone <body data-pagina="inicio|explorador|...">.
(function () {
  const PAGES = [
    ["index.html", "inicio", "Inicio"],
    ["explorador.html", "explorador", "Explorador 3D"],
    ["validacion.html", "validacion", "¿Es casualidad?"],
    ["metodo.html", "metodo", "Método y datos"],
    ["procedencia.html", "procedencia", "Procedencia y ética"],
    ["glosario.html", "glosario", "Glosario"],
    ["presentacion.html", "presentacion", "Presentación"],
  ];
  const here = document.body.dataset.pagina;
  const logo = `<svg width="22" height="22" viewBox="0 0 22 22" aria-hidden="true"><path d="M2 5h18" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"/><g stroke="var(--accent)" stroke-width="1.8" stroke-linecap="round"><path d="M5 5v13"/><path d="M9 5v10"/><path d="M13 5v14"/><path d="M17 5v9"/></g><g fill="var(--accent)"><circle cx="5" cy="10" r="1.6"/><circle cx="13" cy="9" r="1.6"/><circle cx="13" cy="13" r="1.6"/><circle cx="9" cy="12" r="1.6"/></g></svg>`;
  const head = document.createElement("header");
  head.className = "sitehead";
  head.innerHTML = `<div class="in"><a class="brand" href="index.html">${logo}Buscador de <span>Huánuco</span></a>
    <nav class="sitenav" aria-label="Secciones">${PAGES.map(([h, k, t]) => `<a href="${h}"${k === here ? ' aria-current="page"' : ""}>${t}</a>`).join("")}</nav></div>`;
  document.body.prepend(head);
  if (!document.body.dataset.sinPie) {
    const foot = document.createElement("footer");
    foot.className = "sitefoot";
    foot.innerHTML = `<div class="in"><span>Binary Warmis · Hackatón Global del Quipu 2026</span><span>Datos: Open Quipu (OKR 2.1.0, MIT) · ficha QU1001 de Alejo Rojas · solo corpus oficial</span></div>`;
    document.body.append(foot);
  }
})();
