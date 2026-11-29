import { useEffect, type ReactNode } from "react";
import { useNavigate } from "react-router-dom";
import Encabezado from "../../componentes/Encabezado";
import Pie from "../../componentes/Pie";
import "../../melissa/estilos-originales.css";
import "../../melissa/ajustes.css";

// Marco de las páginas que vienen del visor de Melissa: encabezado y pie comunes, estilos acotados a .pg-melissa.
// Los enlaces internos (/sala, /como-funciona…) navegan dentro de la app; los «#sección» quedan como anclas.
export default function PaginaMelissa({ pagina, titulo, children }: { pagina: string; titulo: string; children: ReactNode }) {
  const navegar = useNavigate();
  useEffect(() => { document.title = titulo; window.scrollTo(0, 0); }, [titulo]);
  const interceptar = (e: React.MouseEvent) => {
    const a = (e.target as HTMLElement).closest("a");
    const href = a?.getAttribute("href");
    if (!a || !href || !href.startsWith("/") || href.startsWith("/api") || a.target || e.metaKey || e.ctrlKey) return;
    e.preventDefault();
    navegar(href);
  };
  return (
    <>
      <Encabezado aqui={pagina} />
      <div className={`pg-melissa pg-${pagina}`} onClick={interceptar}>{children}</div>
      <Pie />
    </>
  );
}
