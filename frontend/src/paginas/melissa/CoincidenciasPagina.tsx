import { useNavigate } from "react-router-dom";
import PaginaMelissa from "./PaginaMelissa";
import HuanucoReference from "../../melissa/HuanucoReference";
import Coincidencias from "../../melissa/Coincidencias";
import { referencia } from "../../melissa/datos";

// Coincidencias por grupo frente al modelo de Huánuco (Melissa), con la referencia de Loren.
export default function CoincidenciasPagina() {
  const navegar = useNavigate();
  return (
    <PaginaMelissa pagina="coincidencias" titulo="Coincidencias con Huánuco">
      <main className="page coincidencias-page">
        <HuanucoReference reference={referencia} />
        <Coincidencias onExplore={(_quipu, kh) => navegar(`/sala/${kh}`)} />
      </main>
    </PaginaMelissa>
  );
}
