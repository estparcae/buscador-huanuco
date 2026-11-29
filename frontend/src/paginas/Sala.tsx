import { useEffect } from "react";
import Encabezado from "../componentes/Encabezado";
import hud from "../museo/hud.html?raw";
import "../estilos/museo.css";
import { iniciar, destruir } from "../museo/main.js";

// La sala de quipus: el motor 3D (three.js) se monta sobre la interfaz fija de hud.html.
export default function Sala() {
  useEffect(() => {
    const b = document.body;
    b.classList.add("inmersivo"); b.dataset.vista = "sala"; b.dataset.pagina = "explorador";
    document.title = "Sala de quipus";
    iniciar();
    return () => { destruir(); b.classList.remove("inmersivo", "cajon-on", "foto"); delete b.dataset.vista; };
  }, []);
  return (
    <>
      <Encabezado aqui="sala" />
      <div dangerouslySetInnerHTML={{ __html: hud }} />
    </>
  );
}
