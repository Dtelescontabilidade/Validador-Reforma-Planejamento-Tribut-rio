import { FormEvent, useState } from "react";
import { useNavigate } from "react-router-dom";
import { api } from "../lib/api";
import { Erro } from "../components/Layout";

export default function Login() {
  const [email, setEmail] = useState("");
  const [senha, setSenha] = useState("");
  const [erro, setErro] = useState<string | null>(null);
  const [enviando, setEnviando] = useState(false);
  const navegar = useNavigate();

  async function entrar(e: FormEvent) {
    e.preventDefault();
    setEnviando(true);
    setErro(null);
    try {
      await api.login(email, senha);
      navegar("/");
    } catch (err) {
      setErro(err instanceof Error ? err.message : "Falha no login");
    } finally {
      setEnviando(false);
    }
  }

  return (
    <div className="flex min-h-screen items-center justify-center px-4">
      <form onSubmit={entrar} className="w-full max-w-sm rounded-xl border border-base-linha bg-white p-8 shadow-sm">
        <p className="text-xs font-semibold uppercase tracking-widest text-marca">Inteligência Tributária</p>
        <h1 className="mb-6 mt-1 text-xl font-semibold">Entrar</h1>
        <Erro mensagem={erro} />
        <label className="mb-1 block text-sm font-medium">E-mail</label>
        <input
          type="email"
          required
          autoComplete="username"
          value={email}
          onChange={(e) => setEmail(e.target.value)}
          className="mb-4 w-full rounded-md border border-base-linha px-3 py-2 text-sm focus:border-marca focus:outline-none"
        />
        <label className="mb-1 block text-sm font-medium">Senha</label>
        <input
          type="password"
          required
          autoComplete="current-password"
          value={senha}
          onChange={(e) => setSenha(e.target.value)}
          className="mb-6 w-full rounded-md border border-base-linha px-3 py-2 text-sm focus:border-marca focus:outline-none"
        />
        <button
          disabled={enviando}
          className="w-full rounded-md bg-marca px-4 py-2 text-sm font-medium text-white hover:bg-marca-escuro disabled:opacity-60"
        >
          {enviando ? "Entrando…" : "Entrar"}
        </button>
      </form>
    </div>
  );
}
