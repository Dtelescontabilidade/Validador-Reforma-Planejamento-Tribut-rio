// Cliente da API. O token fica apenas em memória de sessão (sessionStorage), nunca em código.

const BASE = "/api/v1";
const CHAVE_TOKEN = "it_token";

export class ErroApi extends Error {
  constructor(public status: number, mensagem: string, public corpo?: unknown) {
    super(mensagem);
  }
}

export function obterToken(): string | null {
  try {
    return sessionStorage.getItem(CHAVE_TOKEN);
  } catch {
    return null;
  }
}

export function definirToken(token: string | null) {
  try {
    if (token) sessionStorage.setItem(CHAVE_TOKEN, token);
    else sessionStorage.removeItem(CHAVE_TOKEN);
  } catch {
    /* armazenamento indisponível: sessão só em memória */
  }
}

async function requisicao<T>(caminho: string, init: RequestInit = {}): Promise<T> {
  const headers = new Headers(init.headers);
  const token = obterToken();
  if (token) headers.set("Authorization", `Bearer ${token}`);
  const r = await fetch(`${BASE}${caminho}`, { ...init, headers });
  const corpo = r.headers.get("content-type")?.includes("json") ? await r.json() : await r.text();
  if (!r.ok) {
    if (r.status === 401) definirToken(null);
    const detalhe = typeof corpo === "object" && corpo && "detail" in corpo ? (corpo as { detail: unknown }).detail : corpo;
    throw new ErroApi(r.status, typeof detalhe === "string" ? detalhe : JSON.stringify(detalhe), corpo);
  }
  return corpo as T;
}

// ---------- tipos ----------
export interface Estabelecimento {
  id: string;
  cnpj: string;
  matriz: boolean;
  cnae_principal: string | null;
  municipio: string | null;
  uf: string | null;
  inscricao_estadual: string | null;
  fonte_cadastral: string;
  confianca: string;
}

export interface Empresa {
  id: string;
  cnpj_raiz: string;
  razao_social: string;
  nome_fantasia: string | null;
  criado_em: string;
  estabelecimentos: Estabelecimento[];
}

export interface Pendencia {
  codigo: string;
  mensagem: string;
  severidade: string;
  linha: number | null;
}

export interface Arquivo {
  id: string;
  empresa_id: string | null;
  nome_original: string;
  sha256: string;
  tamanho_bytes: number;
  tipo: string;
  status: string;
  cnpj: string | null;
  nome_empresarial: string | null;
  data_inicial: string | null;
  data_final: string | null;
  versao_leiaute: string | null;
  finalidade: string | null;
  total_linhas: number | null;
  pendencias: Pendencia[];
  criado_em: string;
}

export interface Metrica {
  valor: number | null;
  disponivel_a_partir_da_fase: number | null;
}

export type Painel = Record<string, Metrica> & { arquivos_por_tipo: Record<string, number> };

// ---------- chamadas ----------
export const api = {
  async login(email: string, senha: string) {
    const body = new URLSearchParams({ username: email, password: senha });
    const r = await requisicao<{ access_token: string }>("/auth/login", { method: "POST", body });
    definirToken(r.access_token);
  },
  me: () => requisicao<{ nome: string; email: string; papel: string }>("/auth/me"),
  painel: () => requisicao<Painel>("/painel/resumo"),
  empresas: () => requisicao<Empresa[]>("/empresas"),
  criarEmpresa: (dados: { razao_social: string; nome_fantasia?: string; estabelecimento: { cnpj: string; uf?: string } }) =>
    requisicao<Empresa>("/empresas", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(dados),
    }),
  arquivos: (empresaId?: string) => requisicao<Arquivo[]>(`/arquivos${empresaId ? `?empresa_id=${empresaId}` : ""}`),
  enviarArquivo: (arquivo: File, empresaId?: string) => {
    const fd = new FormData();
    fd.append("arquivo", arquivo);
    if (empresaId) fd.append("empresa_id", empresaId);
    return requisicao<Arquivo>("/arquivos", { method: "POST", body: fd });
  },
};

// ---------- formatação ----------
export function formatarCnpj(c: string | null): string {
  if (!c) return "—";
  if (c.length === 8) return `${c.slice(0, 2)}.${c.slice(2, 5)}.${c.slice(5, 8)}`;
  return `${c.slice(0, 2)}.${c.slice(2, 5)}.${c.slice(5, 8)}/${c.slice(8, 12)}-${c.slice(12)}`;
}

export function formatarData(iso: string | null): string {
  if (!iso) return "—";
  const [a, m, d] = iso.slice(0, 10).split("-");
  return `${d}/${m}/${a}`;
}

export const ROTULO_TIPO: Record<string, string> = {
  efd_icms_ipi: "EFD ICMS/IPI",
  efd_contribuicoes: "EFD-Contribuições",
  ecd: "ECD",
  ecf: "ECF",
  balancete: "Balancete",
  inventario: "Inventário",
  desconhecido: "Não identificado",
};
