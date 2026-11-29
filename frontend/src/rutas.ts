// Páginas del sitio. Las que todavía no se portaron a React se sirven estáticas desde /p/ (etapa 1b).
export const PAGINAS: [href: string, clave: string, titulo: string, spa: boolean][] = [
  ["/", "inicio", "Inicio", true],
  ["/sala", "sala", "Sala de quipus", true],
  ["/p/validacion.html", "validacion", "¿Es casualidad?", false],
  ["/p/metodo.html", "metodo", "Método y datos", false],
  ["/p/procedencia.html", "procedencia", "Procedencia y ética", false],
  ["/p/glosario.html", "glosario", "Glosario", false],
  ["/p/presentacion.html", "presentacion", "Presentación", false],
];
