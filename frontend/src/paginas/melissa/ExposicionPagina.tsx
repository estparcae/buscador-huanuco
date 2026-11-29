import PaginaMelissa from "./PaginaMelissa";
import Exposicion from "../../melissa/Exposicion";
import { referencia } from "../../melissa/datos";

export default function ExposicionPagina() {
  return <PaginaMelissa pagina="exposicion" titulo="Exposición"><Exposicion reference={referencia} /></PaginaMelissa>;
}
