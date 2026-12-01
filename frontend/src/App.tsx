import { Navigate, Route, Routes } from "react-router-dom";
import Layout from "./components/Layout";
import { obterToken } from "./lib/api";
import Arquivos from "./pages/Arquivos";
import Empresas from "./pages/Empresas";
import Login from "./pages/Login";
import Painel from "./pages/Painel";

function Protegida({ children }: { children: JSX.Element }) {
  return obterToken() ? children : <Navigate to="/login" replace />;
}

export default function App() {
  return (
    <Routes>
      <Route path="/login" element={<Login />} />
      <Route element={<Protegida><Layout /></Protegida>}>
        <Route index element={<Painel />} />
        <Route path="empresas" element={<Empresas />} />
        <Route path="arquivos" element={<Arquivos />} />
      </Route>
      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  );
}
