import { useEffect } from "react";
import html from "../contenido/presentacion.html?raw";
import "../../estilos/presentacion.css";
import "../../vendor/tejido.js"; // define window.tejer (animación del emblema)
import { iniciar } from "../scripts/presentacion.js";

// Presentación a pantalla completa (láminas 1920 × 1080 escaladas): sin encabezado del sitio.
export default function Presentacion() {
  useEffect(() => {
    document.title = "Presentación · Buscador de Huánuco";
    document.documentElement.classList.add("modo-presentacion");
    const fin = iniciar();
    return () => { document.documentElement.classList.remove("modo-presentacion"); if (typeof fin === "function") fin(); };
  }, []);
  return <div className="pg-presentacion" dangerouslySetInnerHTML={{ __html: html }} />;
}
