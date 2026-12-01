import { useEffect, useState } from "react";
import { api, Painel as PainelT, ROTULO_TIPO } from "../lib/api";
import { Erro, Titulo } from "../components/Layout";

const CARTOES: { chave: string; rotulo: string }[] = [
  { chave: "empresas_cadastradas", rotulo: "Empresas cadastradas" },
  { chave: "arquivos_importados", rotulo: "Arquivos importados" },
  { chave: "processamentos_realizados", rotulo: "Processamentos realizados" },
  { chave: "arquivos_com_pendencias", rotulo: "Arquivos com pendências" },
  { chave: "diagnosticos_concluidos", rotulo: "Diagnósticos concluídos" },
  { chave: "analises_pendentes", rotulo: "Análises pendentes" },
  { chave: "oportunidades_tributarias", rotulo: "Oportunidades tributárias" },
  { chave: "creditos_potenciais", rotulo: "Créditos potenciais" },
  { chave: "economia_estimada", rotulo: "Economia tributária estimada" },
  { chave: "alertas_legislativos", rotulo: "Alertas legislativos" },
  { chave: "planejamentos_em_andamento", rotulo: "Planejamentos em andamento" },
];

export default function Painel() {
  const [dados, setDados] = useState<PainelT | null>(null);
  const [erro, setErro] = useState<string | null>(null);

  useEffect(() => {
    api.painel().then(setDados).catch((e) => setErro(e.message));
  }, []);

  return (
    <>
      <Titulo sub="Indicadores calculados a partir dos dados efetivamente processados.">Painel</Titulo>
      <Erro mensagem={erro} />
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">
        {CARTOES.map(({ chave, rotulo }) => {
          const m = dados?.[chave];
          const futura = m && m.valor === null;
          return (
            <div key={chave} className="rounded-xl border border-base-linha bg-white p-5">
              <p className="text-sm text-tinta-suave">{rotulo}</p>
              {futura ? (
                <p className="mt-3 text-sm text-tinta-suave">Disponível a partir da Fase {m.disponivel_a_partir_da_fase}</p>
              ) : (
                <p className="mt-2 text-3xl font-semibold tabular-nums">{m ? m.valor : "…"}</p>
              )}
            </div>
          );
        })}
      </div>
      {dados && Object.keys(dados.arquivos_por_tipo).length > 0 && (
        <section className="mt-8 rounded-xl border border-base-linha bg-white p-5">
          <h2 className="mb-3 text-sm font-semibold">Arquivos por tipo</h2>
          <ul className="space-y-1 text-sm">
            {Object.entries(dados.arquivos_por_tipo).map(([t, n]) => (
              <li key={t} className="flex justify-between border-b border-base-linha py-1 last:border-0">
                <span>{ROTULO_TIPO[t] ?? t}</span>
                <span className="tabular-nums">{n}</span>
              </li>
            ))}
          </ul>
        </section>
      )}
    </>
  );
}
