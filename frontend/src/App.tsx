import { lazy, Suspense } from "react";
import { Route, Routes } from "react-router-dom";
import Inicio from "./paginas/Inicio";

// Cada página se carga aparte (la sala y la vista clásica traen three.js).
const Sala = lazy(() => import("./paginas/Sala"));
const Validacion = lazy(() => import("./paginas/lectura/Validacion"));
const Metodo = lazy(() => import("./paginas/lectura/Metodo"));
const Procedencia = lazy(() => import("./paginas/lectura/Procedencia"));
const Glosario = lazy(() => import("./paginas/lectura/Glosario"));
const Presentacion = lazy(() => import("./paginas/lectura/Presentacion"));
const Clasico = lazy(() => import("./paginas/lectura/Clasico"));

export default function App() {
  return (
    <Suspense fallback={null}>
      <Routes>
        <Route path="/" element={<Inicio />} />
        <Route path="/sala" element={<Sala />} />
        <Route path="/sala/:clave" element={<Sala />} />
        <Route path="/validacion" element={<Validacion />} />
        <Route path="/metodo" element={<Metodo />} />
        <Route path="/procedencia" element={<Procedencia />} />
        <Route path="/glosario" element={<Glosario />} />
        <Route path="/presentacion" element={<Presentacion />} />
        <Route path="/clasico" element={<Clasico />} />
        <Route path="*" element={<Inicio />} />
      </Routes>
    </Suspense>
  );
}
