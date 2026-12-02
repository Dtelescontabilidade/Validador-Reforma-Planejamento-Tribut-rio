"""Gera web/teste/casos_simulacao.json com entradas e saídas do motor Python (referência)."""
import json
import random
import sys
from dataclasses import asdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "backend"))
from app.domain.planejamento import EMPRESA_DEMO, calendario, comparar, comparar_fornecedores  # noqa: E402
from app.domain.planejamento.regimes import DadosEmpresa  # noqa: E402

rnd = random.Random(2026)
entradas = [asdict(EMPRESA_DEMO)]
receitas = [0, 15_000_000, 30_000_000, 60_000_000, 150_000_000, 300_000_000, 359_999_999, 360_000_000, 360_000_001,
            420_000_000, 480_000_000, 480_000_001, 500_000_000, 650_000_000, 7_800_000_000, 7_800_000_001]
for R in receitas + [rnd.randint(1, 900_000_000) for _ in range(60)]:
    desp = rnd.randint(0, max(1, R // 3))
    entradas.append(dict(
        receita_bruta=R, compras=rnd.randint(0, max(1, R)), folha_clt=rnd.randint(0, max(1, R // 4)),
        pro_labore=rnd.randint(0, 30_000_000), despesas_operacionais=desp, despesas_com_credito=rnd.randint(0, desp),
        aliquota_icms_saida=rnd.choice(["17", "18", "19,5", "20", "12", "7"]),
        credito_icms_compras=rnd.choice(["18", "12", "7", "4", "0", "17,5"]),
        rat=rnd.choice(["1", "2", "3"]), terceiros=rnd.choice(["5,8", "5,2", "0"]),
        adicoes_lucro_real=rnd.choice([0, 0, rnd.randint(0, 50_000_000)])))

casos = []
for e in entradas:
    res = comparar(DadosEmpresa(**e))
    saida = {"menor_carga": res["menor_carga"], "regimes": {
        r.regime: {"elegivel": r.elegivel, "total": r.total, "lucro_liquido": r.lucro_liquido,
                   "linhas": [[linha.tributo, linha.valor] for linha in r.linhas]} for r in res["resultados"]}}
    casos.append({"entrada": e, "saida": saida})

forn = []
for _ in range(60):
    a = {"preco": rnd.randint(0, 5_000_000), "credito_icms": rnd.choice(["18", "12", "7", "4", "0", "1,25", "3,95"])}
    b = {"preco": rnd.randint(0, 5_000_000), "credito_icms": rnd.choice(["18", "12", "7", "4", "0", "1,25", "3,95"])}
    for reg in ("lucro_real", "lucro_presumido", "simples_nacional"):
        r = comparar_fornecedores(a, b, reg)
        forn.append({"a": a, "b": b, "regime": reg, "custo_a": r["a"]["custo"], "custo_b": r["b"]["custo"],
                     "melhor": r["melhor"]})

cal = []
for _ in range(30):
    i, p = rnd.randint(0, 900_000_000), rnd.randint(0, 90_000_000)
    cal.append({"icms": i, "pis_cofins": p, "saida": [[c["ano"], c["icms"], c["pis_cofins"]] for c in calendario(i, p)]})

Path(__file__).with_name("casos_simulacao.json").write_text(json.dumps({"regimes": casos, "fornecedores": forn,
                                                                      "calendario": cal}))
print(f"{len(casos)} casos de regimes, {len(forn)} de fornecedores, {len(cal)} de calendário")
