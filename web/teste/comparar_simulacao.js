// Confere o motor JS contra as saídas do motor Python (casos_simulacao.json).
const S = require("../simulacao.js"), casos = require("./casos_simulacao.json");
let f = 0;
const n = (x) => (typeof x === "bigint" ? Number(x) : x);
for (const c of casos.regimes) {
  const r = S.comparar(c.entrada);
  const obt = { menor_carga: r.menor_carga, regimes: Object.fromEntries(r.resultados.map((x) => [x.regime, { elegivel: x.elegivel, total: n(x.total), lucro_liquido: n(x.lucro_liquido), linhas: x.linhas.map((l) => [l.tributo, n(l.valor)]) }])) };
  if (JSON.stringify(obt) !== JSON.stringify(c.saida)) { f++; if (f < 4) console.log("DIVERGE regimes", JSON.stringify(c.entrada), "\n JS", JSON.stringify(obt), "\n PY", JSON.stringify(c.saida)); }
}
for (const c of casos.fornecedores) {
  const r = S.compararFornecedores(c.a, c.b, c.regime);
  if (n(r.a.custo) !== c.custo_a || n(r.b.custo) !== c.custo_b || r.melhor !== c.melhor) { f++; console.log("DIVERGE fornecedores", JSON.stringify(c)); }
}
for (const c of casos.calendario) {
  const r = S.calendario(c.icms, c.pis_cofins).map((x) => [x.ano, n(x.icms), n(x.pis_cofins)]);
  if (JSON.stringify(r) !== JSON.stringify(c.saida)) { f++; console.log("DIVERGE calendário", JSON.stringify(c)); }
}
const tot = casos.regimes.length + casos.fornecedores.length + casos.calendario.length;
console.log(f ? `${f} divergências em ${tot} casos` : `OK: ${tot} casos idênticos ao Python ao centavo (${casos.regimes.length} regimes, ${casos.fornecedores.length} fornecedores, ${casos.calendario.length} calendários)`);
process.exit(f ? 1 : 0);
