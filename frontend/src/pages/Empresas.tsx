import { FormEvent, useEffect, useState } from "react";
import { api, Empresa, formatarCnpj } from "../lib/api";
import { Erro, Titulo } from "../components/Layout";

const CONFIANCA: Record<string, string> = {
  confirmado_fonte_oficial: "Confirmado (fonte oficial)",
  calculado_documentos: "Calculado de documentos",
  estimado: "Estimado",
  pendente_validacao: "Pendente de validação",
  nao_confirmado: "Não confirmado",
};

export default function Empresas() {
  const [empresas, setEmpresas] = useState<Empresa[]>([]);
  const [erro, setErro] = useState<string | null>(null);
  const [form, setForm] = useState({ razao_social: "", nome_fantasia: "", cnpj: "", uf: "" });

  const carregar = () => api.empresas().then(setEmpresas).catch((e) => setErro(e.message));
  useEffect(() => {
    carregar();
  }, []);

  async function salvar(e: FormEvent) {
    e.preventDefault();
    setErro(null);
    try {
      await api.criarEmpresa({
        razao_social: form.razao_social,
        nome_fantasia: form.nome_fantasia || undefined,
        estabelecimento: { cnpj: form.cnpj, uf: form.uf ? form.uf.toUpperCase() : undefined },
      });
      setForm({ razao_social: "", nome_fantasia: "", cnpj: "", uf: "" });
      carregar();
    } catch (err) {
      setErro(err instanceof Error ? err.message : "Erro ao salvar");
    }
  }

  const campo = "rounded-md border border-base-linha px-3 py-2 text-sm focus:border-marca focus:outline-none";

  return (
    <>
      <Titulo sub="Cadastro manual. A consulta automática em fonte oficial chega na Fase 2.">Empresas</Titulo>
      <Erro mensagem={erro} />
      <form onSubmit={salvar} className="mb-8 grid gap-3 rounded-xl border border-base-linha bg-white p-5 md:grid-cols-5">
        <input className={`${campo} md:col-span-2`} placeholder="Razão social" required value={form.razao_social}
          onChange={(e) => setForm({ ...form, razao_social: e.target.value })} />
        <input className={campo} placeholder="Nome fantasia" value={form.nome_fantasia}
          onChange={(e) => setForm({ ...form, nome_fantasia: e.target.value })} />
        <input className={campo} placeholder="CNPJ (numérico ou alfanumérico)" required value={form.cnpj}
          onChange={(e) => setForm({ ...form, cnpj: e.target.value })} />
        <div className="flex gap-2">
          <input className={`${campo} w-16`} placeholder="UF" maxLength={2} value={form.uf}
            onChange={(e) => setForm({ ...form, uf: e.target.value })} />
          <button className="flex-1 rounded-md bg-marca px-4 py-2 text-sm font-medium text-white hover:bg-marca-escuro">
            Cadastrar
          </button>
        </div>
      </form>

      <div className="overflow-hidden rounded-xl border border-base-linha bg-white">
        <table className="w-full text-sm">
          <thead className="bg-base text-left text-tinta-suave">
            <tr>
              <th className="px-4 py-3 font-medium">Razão social</th>
              <th className="px-4 py-3 font-medium">Raiz CNPJ</th>
              <th className="px-4 py-3 font-medium">Estabelecimentos</th>
              <th className="px-4 py-3 font-medium">Confiança cadastral</th>
            </tr>
          </thead>
          <tbody>
            {empresas.length === 0 && (
              <tr><td colSpan={4} className="px-4 py-6 text-center text-tinta-suave">Nenhuma empresa cadastrada.</td></tr>
            )}
            {empresas.map((e) => (
              <tr key={e.id} className="border-t border-base-linha align-top">
                <td className="px-4 py-3">
                  <p className="font-medium">{e.razao_social}</p>
                  {e.nome_fantasia && <p className="text-tinta-suave">{e.nome_fantasia}</p>}
                </td>
                <td className="px-4 py-3 font-mono">{formatarCnpj(e.cnpj_raiz)}</td>
                <td className="px-4 py-3">
                  {e.estabelecimentos.map((s) => (
                    <p key={s.id} className="font-mono">
                      {formatarCnpj(s.cnpj)} {s.matriz ? "(matriz)" : ""} {s.uf ?? ""}
                    </p>
                  ))}
                </td>
                <td className="px-4 py-3 text-tinta-suave">
                  {CONFIANCA[e.estabelecimentos[0]?.confianca] ?? e.estabelecimentos[0]?.confianca}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </>
  );
}
