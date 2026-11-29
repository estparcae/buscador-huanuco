import { lazy, Suspense } from "react";
import { Route, Routes } from "react-router-dom";
import Inicio from "./paginas/Inicio";

// La sala trae three.js: se carga aparte para que el inicio abra rápido.
const Sala = lazy(() => import("./paginas/Sala"));

export default function App() {
  return (
    <Suspense fallback={null}>
      <Routes>
        <Route path="/" element={<Inicio />} />
        <Route path="/sala" element={<Sala />} />
        <Route path="/sala/:clave" element={<Sala />} />
        <Route path="*" element={<Inicio />} />
      </Routes>
    </Suspense>
  );
}
