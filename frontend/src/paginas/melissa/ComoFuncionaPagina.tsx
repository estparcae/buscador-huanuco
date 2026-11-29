import PaginaMelissa from "./PaginaMelissa";
import ComoFunciona from "../../melissa/ComoFunciona";
import { referencia } from "../../melissa/datos";

export default function ComoFuncionaPagina() {
  return <PaginaMelissa pagina="como-funciona" titulo="Cómo funciona"><ComoFunciona reference={referencia} /></PaginaMelissa>;
}
