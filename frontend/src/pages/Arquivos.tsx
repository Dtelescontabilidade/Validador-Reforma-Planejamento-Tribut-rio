import { Fragment, useEffect, useRef, useState } from "react";
import { api, Arquivo, Empresa, formatarCnpj, formatarData, ROTULO_TIPO } from "../lib/api";
import { Erro, Titulo } from "../components/Layout";

const STATUS: Record<string, { rotulo: string; cor: string }> = {
  identificado: { rotulo: "Identificado", cor: "bg-ok/10 text-ok" },
  com_pendencias: { rotulo: "Com pendências", cor: "bg-alerta/10 text-alerta" },
  erro: { rotulo: "Erro", cor: "bg-erro/10 text-erro" },
  processado: { rotulo: "Processado", cor: "bg-ok/10 text-ok" },
};

export default function Arquivos() {
  const [arquivos, setArquivos] = useState<Arquivo[]>([]);
  const [empresas, setEmpresas] = useState<Empresa[]>([]);
  const [empresaId, setEmpresaId] = useState("");
  const [erro, setErro] = useState<string | null>(null);
  const [enviando, setEnviando] = useState(false);
  const [aberto, setAberto] = useState<string | null>(null);
  const input = useRef<HTMLInputElement>(null);

  const carregar = () => api.arquivos().then(setArquivos).catch((e) => setErro(e.message));
  useEffect(() => {
    carregar();
    api.empresas().then(setEmpresas).catch(() => undefined);
  }, []);

  async function enviar() {
    const lista = input.current?.files;
    if (!lista || lista.length === 0) return;
    setEnviando(true);
    setErro(null);
    const falhas: string[] = [];
    for (const f of Array.from(lista)) {
      try {
        await api.enviarArquivo(f, empresaId || undefined);
      } catch (e) {
        falhas.push(`${f.name}: ${e instanceof Error ? e.message : "erro"}`);
      }
    }
    if (falhas.length) setErro(falhas.join(" · "));
    if (input.current) input.current.value = "";
    setEnviando(false);
    carregar();
  }

  return (
    <>
      <Titulo sub="SPED Fiscal, SPED Contribuições, ECD e ECF. O original é guardado sem alteração, identificado pelo SHA-256.">
        Arquivos
      </Titulo>
      <Erro mensagem={erro} />
      <div className="mb-8 flex flex-wrap items-center gap-3 rounded-xl border border-base-linha bg-white p-5">
        <input ref={input} type="file" multiple accept=".txt" className="text-sm" />
        <select value={empresaId} onChange={(e) => setEmpresaId(e.target.value)}
          className="rounded-md border border-base-linha px-3 py-2 text-sm">
          <option value="">Vincular pelo CNPJ do arquivo</option>
          {empresas.map((e) => <option key={e.id} value={e.id}>{e.razao_social}</option>)}
        </select>
        <button onClick={enviar} disabled={enviando}
          className="rounded-md bg-marca px-4 py-2 text-sm font-medium text-white hover:bg-marca-escuro disabled:opacity-60">
          {enviando ? "Enviando…" : "Importar"}
        </button>
      </div>

      <div className="overflow-hidden rounded-xl border border-base-linha bg-white">
        <table className="w-full text-sm">
          <thead className="bg-base text-left text-tinta-suave">
            <tr>
              <th className="px-4 py-3 font-medium">Arquivo</th>
              <th className="px-4 py-3 font-medium">Tipo / versão</th>
              <th className="px-4 py-3 font-medium">CNPJ</th>
              <th className="px-4 py-3 font-medium">Período</th>
              <th className="px-4 py-3 font-medium">Situação</th>
            </tr>
          </thead>
          <tbody>
            {arquivos.length === 0 && (
              <tr><td colSpan={5} className="px-4 py-6 text-center text-tinta-suave">Nenhum arquivo importado.</td></tr>
            )}
            {arquivos.map((a) => {
              const st = STATUS[a.status] ?? { rotulo: a.status, cor: "bg-base text-tinta-suave" };
              return (
                <Fragment key={a.id}>
                  <tr className="border-t border-base-linha">
                    <td className="px-4 py-3">
                      <p className="font-medium">{a.nome_original}</p>
                      <p className="font-mono text-xs text-tinta-suave">{a.sha256.slice(0, 16)}… · {a.total_linhas ?? 0} linhas</p>
                    </td>
                    <td className="px-4 py-3">
                      {ROTULO_TIPO[a.tipo] ?? a.tipo}
                      {a.versao_leiaute && <span className="text-tinta-suave"> · v{a.versao_leiaute}</span>}
                      {a.finalidade && <p className="text-xs text-tinta-suave">{a.finalidade}</p>}
                    </td>
                    <td className="px-4 py-3 font-mono">{formatarCnpj(a.cnpj)}</td>
                    <td className="px-4 py-3">{formatarData(a.data_inicial)} a {formatarData(a.data_final)}</td>
                    <td className="px-4 py-3">
                      <span className={`rounded-full px-2 py-1 text-xs font-medium ${st.cor}`}>{st.rotulo}</span>
                      {a.pendencias.length > 0 && (
                        <button onClick={() => setAberto(aberto === a.id ? null : a.id)}
                          className="ml-2 text-xs text-marca underline">
                          {a.pendencias.length} pendência(s)
                        </button>
                      )}
                    </td>
                  </tr>
                  {aberto === a.id && (
                    <tr className="bg-base">
                      <td colSpan={5} className="px-4 py-3">
                        <ul className="space-y-1 text-xs">
                          {a.pendencias.map((p, i) => (
                            <li key={i}>
                              <span className="font-mono font-medium">{p.codigo}</span> — {p.mensagem}
                              {p.linha ? ` (linha ${p.linha})` : ""}
                            </li>
                          ))}
                        </ul>
                      </td>
                    </tr>
                  )}
                </Fragment>
              );
            })}
          </tbody>
        </table>
      </div>
    </>
  );
}
