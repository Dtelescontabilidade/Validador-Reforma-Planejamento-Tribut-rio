import { NavLink, Outlet, useNavigate } from "react-router-dom";
import { definirToken } from "../lib/api";

const itens = [
  { para: "/", rotulo: "Painel" },
  { para: "/empresas", rotulo: "Empresas" },
  { para: "/arquivos", rotulo: "Arquivos" },
];

export default function Layout() {
  const navegar = useNavigate();
  return (
    <div className="flex min-h-screen">
      <aside className="w-56 shrink-0 border-r border-base-linha bg-white">
        <div className="px-5 py-6">
          <p className="text-xs font-semibold uppercase tracking-widest text-marca">Inteligência</p>
          <p className="text-lg font-semibold leading-tight">Tributária</p>
        </div>
        <nav className="flex flex-col gap-1 px-3">
          {itens.map((i) => (
            <NavLink
              key={i.para}
              to={i.para}
              end={i.para === "/"}
              className={({ isActive }) =>
                `rounded-md px-3 py-2 text-sm ${isActive ? "bg-marca-claro font-medium text-marca-escuro" : "text-tinta-suave hover:bg-base"}`
              }
            >
              {i.rotulo}
            </NavLink>
          ))}
        </nav>
        <button
          onClick={() => {
            definirToken(null);
            navegar("/login");
          }}
          className="mx-3 mt-8 rounded-md px-3 py-2 text-left text-sm text-tinta-suave hover:bg-base"
        >
          Sair
        </button>
      </aside>
      <main className="flex-1 overflow-x-auto px-8 py-8">
        <Outlet />
      </main>
    </div>
  );
}

export function Titulo({ children, sub }: { children: React.ReactNode; sub?: string }) {
  return (
    <header className="mb-6">
      <h1 className="text-2xl font-semibold">{children}</h1>
      {sub && <p className="mt-1 text-sm text-tinta-suave">{sub}</p>}
    </header>
  );
}

export function Erro({ mensagem }: { mensagem: string | null }) {
  if (!mensagem) return null;
  return <p className="mb-4 rounded-md border border-erro/30 bg-erro/5 px-4 py-3 text-sm text-erro">{mensagem}</p>;
}
