// Núcleo puro (sem interface): validação de CNPJ e identificação de arquivos SPED.
// Porte fiel de backend/app/domain/cnpj.py e backend/app/domain/sped/detector.py (v0.1.1).
const Nucleo = (() => {
  const P1 = [5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2];
  const P2 = [6, 5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2];

  const normalizarCnpj = (c) => String(c || "").replace(/[.\-\/\s]/g, "").toUpperCase();
  const dvParcial = (base, pesos) => {
    let s = 0;
    for (let i = 0; i < pesos.length; i++) s += (base.charCodeAt(i) - 48) * pesos[i];
    const r = s % 11;
    return r < 2 ? 0 : 11 - r;
  };
  function calcularDv(base12) {
    const b = normalizarCnpj(base12);
    if (!/^[0-9A-Z]{12}$/.test(b)) throw new Error("Base do CNPJ deve ter 12 caracteres alfanuméricos");
    const d1 = dvParcial(b, P1);
    return `${d1}${dvParcial(b + d1, P2)}`;
  }
  function validarCnpj(c) {
    const n = normalizarCnpj(c);
    if (n.length !== 14) throw new Error("CNPJ deve ter 14 posições");
    if (!/^[0-9A-Z]{12}[0-9]{2}$/.test(n)) throw new Error("Formato inválido: 12 alfanuméricos + 2 dígitos verificadores");
    if (new Set(n).size === 1) throw new Error("CNPJ com todos os caracteres iguais");
    if (calcularDv(n.slice(0, 12)) !== n.slice(12)) throw new Error("Dígitos verificadores não conferem");
    return n;
  }
  const cnpjValido = (c) => { try { validarCnpj(c); return true; } catch { return false; } };
  function formatarCnpj(c) {
    if (!c) return "—";
    if (c.length === 8) return `${c.slice(0, 2)}.${c.slice(2, 5)}.${c.slice(5, 8)}`;
    return `${c.slice(0, 2)}.${c.slice(2, 5)}.${c.slice(5, 8)}/${c.slice(8, 12)}-${c.slice(12)}`;
  }

  const CAMPOS = {
    efd_icms_ipi: { versao: 2, finalidade: 3, dt_ini: 4, dt_fin: 5, nome: 6, cnpj: 7, uf: 9 },
    efd_contribuicoes: { versao: 2, finalidade: 3, dt_ini: 6, dt_fin: 7, nome: 8, cnpj: 9, uf: 10 },
    ecd: { dt_ini: 3, dt_fin: 4, nome: 5, cnpj: 6, uf: 7, finalidade: 14 },
    ecf: { versao: 3, cnpj: 4, nome: 5, dt_ini: 10, dt_fin: 11, finalidade: 12 },
  };
  const FINALIDADE = {
    efd_icms_ipi: { 0: "original", 1: "retificadora" },
    efd_contribuicoes: { 0: "original", 1: "retificadora" },
    ecd: { 0: "original", 1: "substituta" },
    ecf: { N: "original", S: "retificadora", F: "original_com_mudanca_forma_tributacao" },
  };
  const MAX_PEND = 50;

  function data(v) {
    if (!v || v.length !== 8 || !/^\d{8}$/.test(v)) return null;
    const d = +v.slice(0, 2), m = +v.slice(2, 4), a = +v.slice(4);
    const dt = new Date(Date.UTC(a, m - 1, d));
    if (a < 1 || dt.getUTCFullYear() !== a || dt.getUTCMonth() !== m - 1 || dt.getUTCDate() !== d) return null;
    return `${String(a).padStart(4, "0")}-${v.slice(2, 4)}-${v.slice(0, 2)}`;
  }
  function tipoPelo0000(c) {
    const g = (i) => (c.length > i ? c[i] : "");
    if (g(2) === "LECD") return "ecd";
    if (g(2) === "LECF") return "ecf";
    if (data(g(4)) && data(g(5))) return "efd_icms_ipi";
    if (data(g(6)) && data(g(7))) return "efd_contribuicoes";
    return "desconhecido";
  }

  const utf8 = new TextDecoder("utf-8", { fatal: true });
  const latin1 = new TextDecoder("latin1");
  const isWs = (b) => b === 32 || b === 9 || b === 10 || b === 13 || b === 11 || b === 12;

  // Recebe pedaços (Uint8Array) em ordem; devolve o resultado da identificação ao final.
  function criarDetector() {
    const r = {
      tipo: "desconhecido", cnpj: null, nome: null, uf: null, data_inicial: null, data_final: null,
      versao_leiaute: null, finalidade: null, codificacao: null, tamanho_bytes: 0, total_linhas: 0,
      contagem_registros: {}, cabecalho: {}, pendencias: [],
    };
    const pend = (codigo, mensagem, severidade = "erro", linha = null) => r.pendencias.push({ codigo, mensagem, severidade, linha });
    let resto = null, n = 0, fora = 0, cod = "utf-8", campos0000 = null, tipo = "desconhecido";
    let total9999 = null, linha9999 = null, apos9999 = false, primeira = true;
    const cont = new Map(), dec9900 = {};

    function texto(b) {
      if (cod === "utf-8") {
        try { return utf8.decode(b); } catch { cod = "latin-1"; }
      }
      return latin1.decode(b);
    }
    function linha(b) {
      if (linha9999 !== null) {
        for (let i = 0; i < b.length; i++) if (!isWs(b[i])) { apos9999 = true; break; }
        return;
      }
      if (primeira) {
        primeira = false;
        if (b.length >= 3 && b[0] === 0xef && b[1] === 0xbb && b[2] === 0xbf) { b = b.subarray(3); r.cabecalho.bom = "utf-8"; }
      }
      let fim = b.length;
      while (fim > 0 && (b[fim - 1] === 13 || b[fim - 1] === 10)) fim--;
      b = b.subarray(0, fim);
      let alto = false, vazio = true;
      for (let i = 0; i < b.length; i++) { if (b[i] >= 0x80) alto = true; if (!isWs(b[i])) vazio = false; }
      if (cod === "utf-8" && alto) { try { utf8.decode(b); } catch { cod = "latin-1"; } }
      if (vazio) return;
      n++;
      if (b[0] !== 0x7c) {
        fora++;
        if (fora <= MAX_PEND) pend("LINHA_FORA_PADRAO", "Linha não inicia com '|'", "erro", n);
        return;
      }
      let j = 1;
      while (j < b.length && b[j] !== 0x7c) j++;
      const reg = latin1.decode(b.subarray(1, j));
      cont.set(reg, (cont.get(reg) || 0) + 1);
      if (n === 1) {
        if (reg !== "0000") pend("SEM_0000", "Primeira linha não é o registro 0000", "erro", 1);
        else { campos0000 = texto(b).split("|"); tipo = tipoPelo0000(campos0000); }
      } else if (reg === "I010" && tipo === "ecd") {
        const c = texto(b).split("|"); if (c.length > 3) r.versao_leiaute = c[3];
      } else if (reg === "9900") {
        const c = texto(b).split("|");
        if (c.length > 3) {
          if (/^\s*[+-]?\d+\s*$/.test(c[3])) dec9900[c[2]] = parseInt(c[3], 10);
          else pend("9900_INVALIDO", "Quantidade não numérica no 9900", "erro", n);
        }
      } else if (reg === "9999") {
        linha9999 = n;
        const c = texto(b).split("|");
        if (c.length > 2 && /^\s*[+-]?\d+\s*$/.test(c[2])) total9999 = parseInt(c[2], 10);
        else pend("9999_INVALIDO", "Total de linhas inválido no 9999", "erro", n);
      }
    }

    function adicionar(chunk) {
      r.tamanho_bytes += chunk.length;
      let buf = chunk, ini = 0;
      if (resto) { buf = new Uint8Array(resto.length + chunk.length); buf.set(resto); buf.set(chunk, resto.length); resto = null; }
      let p;
      while ((p = buf.indexOf(10, ini)) !== -1) { linha(buf.subarray(ini, p + 1)); ini = p + 1; }
      if (ini < buf.length) resto = buf.slice(ini);
    }

    function finalizar() {
      if (resto) { linha(resto); resto = null; }
      r.codificacao = cod;
      r.total_linhas = n;
      r.contagem_registros = Object.fromEntries(cont);
      r.tipo = tipo;
      if (fora > MAX_PEND) pend("LINHA_FORA_PADRAO_TOTAL", `${fora} linhas não iniciam com '|' (listadas as primeiras)`);
      if (campos0000 === null && !r.pendencias.some((p) => p.codigo === "SEM_0000"))
        r.pendencias.unshift({ codigo: "SEM_0000", mensagem: "Registro 0000 não encontrado na primeira linha", severidade: "erro", linha: 1 });
      if (tipo === "desconhecido") {
        if (campos0000 !== null) pend("TIPO_NAO_IDENTIFICADO", "Registro 0000 não corresponde a leiaute conhecido");
        return r;
      }
      const mapa = CAMPOS[tipo];
      const campo = (k) => {
        const i = mapa[k];
        if (i === undefined || !campos0000 || campos0000.length <= i) return null;
        return campos0000[i].trim() || null;
      };
      r.nome = campo("nome"); r.uf = campo("uf");
      r.data_inicial = data(campo("dt_ini")); r.data_final = data(campo("dt_fin"));
      if (tipo !== "ecd") r.versao_leiaute = campo("versao");
      const fin = campo("finalidade");
      r.finalidade = (FINALIDADE[tipo] || {})[fin ?? ""] ?? fin;
      for (const k of Object.keys(mapa)) { const v = campo(k); if (v !== null) r.cabecalho[k] = v; }
      const bruto = campo("cnpj");
      if (!bruto) pend("CNPJ_AUSENTE", "CNPJ não informado no 0000");
      else if (!cnpjValido(bruto)) pend("CNPJ_INVALIDO", `CNPJ ${bruto} com dígito verificador inválido`);
      else r.cnpj = validarCnpj(bruto);
      if (!r.data_inicial || !r.data_final) pend("PERIODO_INVALIDO", "Período do 0000 ausente ou inválido");
      else if (r.data_final < r.data_inicial) pend("PERIODO_INVERTIDO", "Data final anterior à inicial");
      if (!r.versao_leiaute) pend("VERSAO_AUSENTE", "Versão do leiaute não identificada", "alerta");
      if (linha9999 === null) pend("SEM_9999", "Registro 9999 ausente: arquivo possivelmente truncado");
      else if (total9999 !== null && total9999 !== n) pend("9999_DIVERGENTE", `9999 declara ${total9999} linhas; arquivo tem ${n}`, "erro", linha9999);
      const regs9900 = Object.keys(dec9900);
      if (!regs9900.length) pend("SEM_9900", "Registros 9900 ausentes");
      else {
        const todos = [...new Set([...cont.keys(), ...regs9900])].sort();
        for (const reg of todos) {
          const dec = dec9900[reg], real = cont.get(reg) || 0;
          if (dec === undefined) pend("9900_SEM_REGISTRO", `Registro ${reg} (${real} linhas) sem 9900`);
          else if (dec !== real) pend("9900_DIVERGENTE", `Registro ${reg}: 9900 declara ${dec}, arquivo tem ${real}`);
        }
      }
      if (apos9999) r.cabecalho.conteudo_apos_9999 = "ignorado (assinatura digital)";
      return r;
    }
    return { adicionar, finalizar };
  }

  return { validarCnpj, cnpjValido, calcularDv, formatarCnpj, normalizarCnpj, criarDetector };
})();
if (typeof module !== "undefined") module.exports = Nucleo;
