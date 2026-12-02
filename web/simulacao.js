// Motores de planejamento — porte fiel de backend/app/domain/planejamento (regimes, fornecedores, reforma).
// Aritmética exata: centavos em BigInt, alíquotas como frações; arredondamento meio-para-cima por tributo.
// Qualquer mudança aqui ou no Python exige rodar web/teste/comparar_simulacao.js.
const Simulacao = (() => {
  const gcd = (a, b) => { a = a < 0n ? -a : a; b = b < 0n ? -b : b; while (b) [a, b] = [b, a % b]; return a || 1n; };
  const Q = (n, d = 1n) => { if (d < 0n) { n = -n; d = -d; } const g = gcd(n, d); return { n: n / g, d: d / g }; };
  const add = (a, b) => Q(a.n * b.d + b.n * a.d, a.d * b.d);
  const sub = (a, b) => Q(a.n * b.d - b.n * a.d, a.d * b.d);
  const mul = (a, b) => Q(a.n * b.n, a.d * b.d);
  const qi = (i) => Q(BigInt(i));
  const pct = (s) => { // "0,65" -> 0,0065
    const t = String(s).replace(",", ".").trim();
    if (!/^\d+(\.\d+)?$/.test(t)) throw new Error(`Percentual inválido: ${s}`);
    const [i, f = ""] = t.split(".");
    return Q(BigInt(i + f), 100n * 10n ** BigInt(f.length));
  };
  const arred = (x) => { if (x.n < 0n) throw new Error("arred só para valores não negativos"); return (2n * x.n + x.d) / (2n * x.d); };
  const floorDiv = (a, b) => { const q = a / b; return (a % b !== 0n && (a < 0n) !== (b < 0n)) ? q - 1n : q; };
  const dividir = (total, partes) => { const p = BigInt(partes), base = floorDiv(total, p); return [...Array(partes - 1).fill(base), total - base * (p - 1n)]; };
  const max0 = (x) => (x > 0n ? x : 0n);
  const brl = (c) => { const v = Number(c) / 100; return v.toLocaleString("pt-BR", { style: "currency", currency: "BRL" }); };

  const FUND = {
    simples_anexo1: "LC 123/2006, Anexo I (redação da LC 155/2016) e art. 18, §§ 1º e 1º-A",
    simples_teto: "LC 123/2006, art. 3º, II (R$ 4.800.000,00)",
    simples_sublimite: "LC 123/2006, arts. 13-A e 19 (sublimite de R$ 3.600.000,00: ICMS fora do DAS)",
    simples_cpp: "LC 123/2006, art. 13, VI e § 3º (CPP no DAS no Anexo I; dispensa de terceiros)",
    presumido_limite: "Lei 9.718/1998, art. 13 (R$ 78.000.000,00)",
    presumido_irpj: "Lei 9.249/1995, art. 15 (8% na revenda) e Lei 9.430/1996, art. 25",
    presumido_csll: "Lei 9.249/1995, art. 20 (12% na revenda) e Lei 9.430/1996, art. 29",
    lc224: "LC 224/2025, art. 4º, § 4º, VII e § 5º; Decreto 12.808/2025 (+10% na presunção sobre a receita acima de R$ 5 mi/ano; CSLL a partir de abr/2026)",
    irpj: "Lei 9.249/1995, art. 3º (15%) e Lei 9.430/1996, arts. 1º e 4º (adicional de 10% acima de R$ 60 mil/trimestre)",
    csll: "Lei 7.689/1988, art. 3º (9%)",
    pis_cofins_cumulativo: "Lei 9.718/1998, arts. 2º, 3º e 8º; Lei 9.715/1998 (0,65% e 3%)",
    exclusao_icms: "STF, RE 574.706 (Tema 69): ICMS destacado fora da base do PIS/COFINS",
    pis_nc: "Lei 10.637/2002, arts. 2º e 3º (1,65%)",
    cofins_nc: "Lei 10.833/2003, arts. 2º e 3º (7,6%)",
    credito_sem_icms: "Lei 14.592/2023 (ICMS excluído da base do crédito de PIS/COFINS)",
    inss: "Lei 8.212/1991, art. 22, I, II e III (20% + RAT; 20% sobre pró-labore) e contribuições a terceiros",
    icms: "Alíquota interna e crédito médio informados pelo usuário (regra de débito e crédito do ICMS)",
  };
  const ANEXO_I = [[18000000n, "4,00", 0n], [36000000n, "7,30", 594000n], [72000000n, "9,50", 1386000n],
    [180000000n, "10,70", 2250000n], [360000000n, "14,30", 8730000n], [480000000n, "19,00", 37800000n]];
  const TETO = 480000000n, SUBLIMITE = 360000000n, LIM_PRESUMIDO = 7800000000n, LIM_LC224 = 500000000n, ADIC = 6000000n;
  const CAMPOS = ["receita_bruta", "compras", "folha_clt", "pro_labore", "despesas_operacionais", "despesas_com_credito"];

  function normalizar(e) {
    const d = { aliquota_icms_saida: "18", credito_icms_compras: "18", rat: "2", terceiros: "5,8", adicoes_lucro_real: 0, ...e };
    for (const k of [...CAMPOS, "adicoes_lucro_real"]) {
      if (!Number.isSafeInteger(Number(d[k]))) throw new Error(`Valor inválido em ${k}`);
      d[k] = BigInt(d[k]);
    }
    for (const k of CAMPOS) if (d[k] < 0n) throw new Error(`${k} não pode ser negativo`);
    if (d.despesas_com_credito > d.despesas_operacionais) throw new Error("despesas com crédito não podem superar as despesas operacionais");
    for (const k of ["aliquota_icms_saida", "credito_icms_compras", "rat", "terceiros"]) pct(d[k]);
    return d;
  }
  const fechar = (r, d) => {
    r.total = r.linhas.reduce((s, l) => s + l.valor, 0n);
    r.lucro_liquido = d.receita_bruta - d.compras - d.despesas_operacionais - d.folha_clt - d.pro_labore - r.total;
    return r;
  };
  const icmsCalc = (d) => { const deb = arred(mul(qi(d.receita_bruta), pct(d.aliquota_icms_saida))), cred = arred(mul(qi(d.compras), pct(d.credito_icms_compras))); return [deb, cred, max0(deb - cred)]; };
  const linhaIcms = (d, alertas) => {
    const [deb, cred, v] = icmsCalc(d);
    if (cred > deb) alertas.push(`ICMS com saldo credor de ${brl(cred - deb)} no ano (não aproveitado na simulação).`);
    return { tributo: "ICMS", valor: v, memoria: `débito ${brl(deb)} − crédito ${brl(cred)}`, fundamento: FUND.icms };
  };
  const linhaInss = (d) => {
    const taxa = add(add(Q(20n, 100n), pct(d.rat)), pct(d.terceiros));
    const v1 = arred(mul(qi(d.folha_clt), taxa)), v2 = arred(mul(qi(d.pro_labore), Q(20n, 100n)));
    return { tributo: "INSS patronal", valor: v1 + v2, memoria: `folha × (20% + RAT ${d.rat}% + terceiros ${d.terceiros}%) = ${brl(v1)}; pró-labore × 20% = ${brl(v2)}`, fundamento: FUND.inss };
  };

  function simples(d) {
    const R = d.receita_bruta;
    if (R > TETO) return { regime: "simples_nacional", elegivel: false, motivo: `Receita acima do teto do Simples. ${FUND.simples_teto}`, linhas: [], alertas: [], total: null, lucro_liquido: null };
    const r = { regime: "simples_nacional", elegivel: true, motivo: null, linhas: [], alertas: [] };
    if (R === 0n) return fechar(r, d);
    const i = ANEXO_I.findIndex((f) => R <= f[0]), [, aliqS, pd] = ANEXO_I[i];
    const efetiva = Q(R * pct(aliqS).n - pd * pct(aliqS).d, R * pct(aliqS).d);
    const das = dividir(R, 12).reduce((s, m) => s + arred(mul(qi(m), efetiva)), 0n);
    const efPct = (Number(efetiva.n * 1000000n / efetiva.d) / 10000).toLocaleString("pt-BR", { maximumFractionDigits: 4 });
    r.linhas.push({ tributo: "DAS (Anexo I)", valor: das, memoria: `${i + 1}ª faixa: (RBT12 × ${aliqS}% − ${brl(pd)}) ÷ RBT12 = ${efPct}% efetiva, mês a mês`, fundamento: `${FUND.simples_anexo1}; ${FUND.simples_cpp}` });
    if (R > SUBLIMITE) {
      r.alertas.push("Receita acima do sublimite de R$ 3,6 mi: ICMS recolhido fora do DAS, pelo regime normal.");
      const l = linhaIcms(d, r.alertas); l.fundamento = FUND.simples_sublimite; r.linhas.push(l);
    }
    r.alertas.push("Verificar as demais vedações ao Simples (LC 123/2006, art. 17) e a segregação de receitas monofásicas ou com ST, não modeladas.");
    return fechar(r, d);
  }

  function presumido(d, ano = 2026) {
    const R = d.receita_bruta;
    if (R > LIM_PRESUMIDO) return { regime: "lucro_presumido", elegivel: false, motivo: `Receita acima do limite. ${FUND.presumido_limite}`, linhas: [], alertas: [], total: null, lucro_liquido: null };
    const r = { regime: "lucro_presumido", elegivel: true, motivo: null, linhas: [], alertas: [] };
    const icms = linhaIcms(d, r.alertas), [deb] = icmsCalc(d), basePc = R - deb;
    const pis = arred(mul(qi(basePc), pct("0,65"))), cofins = arred(mul(qi(basePc), pct("3")));
    let irpj = 0n, csll = 0n, excTot = 0n; const mi = [], mc = [];
    dividir(R, 4).forEach((rq, k) => {
      const q = k + 1, exc = max0(rq - LIM_LC224 / 4n); excTot += exc;
      const baseI = arred(add(mul(qi(rq - exc), pct("8")), mul(qi(exc), pct("8,8"))));
      const ir = arred(mul(qi(baseI), pct("15"))) + arred(mul(qi(max0(baseI - ADIC)), pct("10")));
      const acresc = !(ano === 2026 && q === 1);
      const baseC = arred(add(mul(qi(rq - exc), pct("12")), mul(qi(exc), acresc ? pct("13,2") : pct("12"))));
      const cs = arred(mul(qi(baseC), pct("9")));
      irpj += ir; csll += cs; mi.push(`T${q}: base ${brl(baseI)} → ${brl(ir)}`); mc.push(`T${q}: base ${brl(baseC)} → ${brl(cs)}`);
    });
    const fl = excTot ? `; ${FUND.lc224}` : "";
    if (excTot) r.alertas.push("Receita acima de R$ 5 mi/ano: acréscimo de 10% na presunção (LC 224/2025) aplicado ao excedente. Há decisões judiciais suspendendo o acréscimo para contribuintes específicos.");
    r.linhas.push(
      { tributo: "IRPJ", valor: irpj, memoria: mi.join("; ") + " (15% + adicional 10% acima de R$ 60 mil/trimestre)", fundamento: `${FUND.presumido_irpj}; ${FUND.irpj}${fl}` },
      { tributo: "CSLL", valor: csll, memoria: mc.join("; ") + " (9%)", fundamento: `${FUND.presumido_csll}; ${FUND.csll}${fl}` },
      { tributo: "PIS", valor: pis, memoria: `(receita − ICMS destacado ${brl(deb)}) × 0,65%`, fundamento: `${FUND.pis_cofins_cumulativo}; ${FUND.exclusao_icms}` },
      { tributo: "COFINS", valor: cofins, memoria: `(receita − ICMS destacado ${brl(deb)}) × 3%`, fundamento: `${FUND.pis_cofins_cumulativo}; ${FUND.exclusao_icms}` },
      icms, linhaInss(d));
    return fechar(r, d);
  }

  function real(d) {
    const R = d.receita_bruta, r = { regime: "lucro_real", elegivel: true, motivo: null, linhas: [], alertas: [] };
    const icms = linhaIcms(d, r.alertas), [deb, credIcms] = icmsCalc(d);
    const baseDeb = R - deb, baseCred = d.compras - credIcms + d.despesas_com_credito;
    const pc = [["PIS", "1,65", FUND.pis_nc], ["COFINS", "7,6", FUND.cofins_nc]].map(([nome, a, f]) => {
      const debito = arred(mul(qi(baseDeb), pct(a))), credito = arred(mul(qi(baseCred), pct(a)));
      if (credito > debito) r.alertas.push(`${nome} com saldo credor de ${brl(credito - debito)} (não aproveitado na simulação).`);
      return { tributo: nome, valor: max0(debito - credito), memoria: `débito ${brl(debito)} − crédito ${brl(credito)}`, fundamento: `${f}; ${FUND.exclusao_icms}; ${FUND.credito_sem_icms}` };
    });
    const inss = linhaInss(d);
    const lair = R - d.compras - d.despesas_operacionais - d.folha_clt - d.pro_labore - inss.valor - icms.valor - pc[0].valor - pc[1].valor + d.adicoes_lucro_real;
    let irpj = 0n, csll = 0n;
    for (const lq of dividir(lair, 4)) {
      const b = max0(lq);
      irpj += arred(mul(qi(b), pct("15"))) + arred(mul(qi(max0(b - ADIC)), pct("10")));
      csll += arred(mul(qi(b), pct("9")));
    }
    if (lair < 0n) r.alertas.push("Prejuízo fiscal no período: compensação futura limitada a 30% do lucro (não simulada).");
    r.linhas.push(
      { tributo: "IRPJ", valor: irpj, memoria: `Lucro antes do IR ${brl(lair)}, apurado por trimestre; 15% + adicional 10% acima de R$ 60 mil/trimestre`, fundamento: FUND.irpj },
      { tributo: "CSLL", valor: csll, memoria: `Lucro antes do IR ${brl(lair)} × 9%, por trimestre`, fundamento: FUND.csll },
      ...pc, icms, inss);
    r.alertas.push("Lucro real trimestral, sem adições/exclusões além das informadas e sem compensação de prejuízos anteriores.");
    return fechar(r, d);
  }

  const PREMISSAS = [
    "Receita, compras e despesas distribuídas igualmente ao longo do ano (RBT12 = receita anual).",
    "CMV igual às compras do ano (sem variação de estoque).",
    "Somente revenda de mercadorias tributadas normalmente (sem monofásico, ST ou alíquota zero).",
    "Arredondamento ao centavo, meio-para-cima, em cada tributo.",
    "FGTS e demais custos iguais em todos os regimes foram desconsiderados.",
  ];
  function comparar(entrada, ano = 2026) {
    if (ano !== 2026) throw new Error("Simulação disponível para 2026 (tributos em vigor).");
    const d = normalizar(entrada), resultados = [simples(d), presumido(d, ano), real(d)];
    const eleg = resultados.filter((x) => x.elegivel);
    const menor = eleg.length ? eleg.reduce((a, b) => (b.total < a.total ? b : a)) : null;
    return { ano, resultados, menor_carga: menor ? menor.regime : null, premissas: PREMISSAS, receita: d.receita_bruta };
  }

  const FUND_F = {
    lucro_real: "Lei 10.637/2002 e Lei 10.833/2003, art. 3º; Lei 14.592/2023",
    lucro_presumido: "Lei 9.718/1998 (PIS/COFINS cumulativo, sem crédito)",
    simples_nacional: "LC 123/2006, art. 23 (optante não apropria créditos)",
  };
  function custoEfetivo(preco, creditoIcms, regime) {
    const p = BigInt(preco); if (p < 0n) throw new Error("preço não pode ser negativo");
    if (!FUND_F[regime]) throw new Error("regime do comprador inválido");
    let icms = 0n, pis = 0n, cofins = 0n;
    if (regime !== "simples_nacional") icms = arred(mul(qi(p), pct(creditoIcms)));
    if (regime === "lucro_real") { pis = arred(mul(qi(p - icms), pct("1,65"))); cofins = arred(mul(qi(p - icms), pct("7,6"))); }
    return { preco: p, credito_icms: icms, credito_pis: pis, credito_cofins: cofins, custo: p - icms - pis - cofins, fundamento: FUND_F[regime] };
  }
  function compararFornecedores(a, b, regime) {
    const ca = custoEfetivo(a.preco, a.credito_icms, regime), cb = custoEfetivo(b.preco, b.credito_icms, regime);
    const melhor = ca.custo < cb.custo ? "a" : cb.custo < ca.custo ? "b" : "empate";
    return { a: ca, b: cb, melhor, diferenca: ca.custo > cb.custo ? ca.custo - cb.custo : cb.custo - ca.custo };
  }

  const FR_ICMS = { 2026: [1n, 1n], 2027: [1n, 1n], 2028: [1n, 1n], 2029: [9n, 10n], 2030: [8n, 10n], 2031: [7n, 10n], 2032: [6n, 10n], 2033: [0n, 1n] };
  function calendario(icms2026, pisCofins2026) {
    const out = [];
    for (let ano = 2026; ano <= 2033; ano++) {
      const [n, dd] = FR_ICMS[ano], fr = Number(n * 100n / dd);
      let cbs, ibs, obs, fund;
      if (ano === 2026) { cbs = "0,9% (teste)"; ibs = "0,1% (teste)"; obs = "Destaque em nota; recolhimento dispensado para quem cumpre as obrigações acessórias."; fund = "LC 214/2025, arts. 343 e 348, § 1º"; }
      else if (ano <= 2028) { cbs = "Alíquota de referência (a definir) − 0,1 p.p."; ibs = "0,1% (0,05% estadual + 0,05% municipal)"; obs = "PIS e COFINS extintos; IPI a zero (exceto ZFM); Imposto Seletivo em vigor."; fund = "LC 214/2025, arts. 344, 346 e 347; EC 132/2023"; }
      else if (ano <= 2032) { cbs = "Alíquota de referência (a definir)"; ibs = `${(ano - 2028) * 10}% da alíquota de referência`; obs = `ICMS e ISS a ${fr}% das alíquotas atuais.`; fund = "LC 214/2025, arts. 361 a 364, 501 e 508"; }
      else { cbs = "Alíquota de referência (a definir)"; ibs = "Integral"; obs = "ICMS e ISS extintos; modelo novo em vigor pleno."; fund = "EC 132/2023; LC 214/2025"; }
      out.push({ ano, pis_cofins: ano === 2026 ? BigInt(pisCofins2026) : 0n, icms_fracao: `${fr}%`, icms: arred(Q(BigInt(icms2026) * n, dd)), cbs, ibs, cbs_ibs_valor: null, observacao: obs, fundamento: fund });
    }
    return out;
  }

  return { comparar, compararFornecedores, custoEfetivo, calendario, brl, _interno: { pct, arred, dividir } };
})();
if (typeof module !== "undefined") module.exports = Simulacao;
