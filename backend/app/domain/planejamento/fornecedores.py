"""Custo efetivo de compra conforme o fornecedor e o regime do comprador (regras de 2026).

- Lucro Real: crédito de ICMS + crédito de PIS/COFINS (9,25%) sobre o valor sem o ICMS, inclusive quando
  o fornecedor é do Simples (Leis 10.637/2002 e 10.833/2003, art. 3º; Lei 14.592/2023).
- Lucro Presumido: só crédito de ICMS (PIS/COFINS cumulativo não gera crédito).
- Simples Nacional: sem créditos (premissa: comprador dentro do sublimite).
- Fornecedor do Simples: crédito de ICMS limitado ao percentual informado na nota (LC 123/2006, art. 23, § 1º).
"""

from __future__ import annotations

from app.domain.planejamento.regimes import arred, pct

FUND = {
    "lucro_real": "Lei 10.637/2002 e Lei 10.833/2003, art. 3º; Lei 14.592/2023",
    "lucro_presumido": "Lei 9.718/1998 (PIS/COFINS cumulativo, sem crédito)",
    "simples_nacional": "LC 123/2006, art. 23 (optante não apropria créditos)",
    "fornecedor_simples": "LC 123/2006, art. 23, § 1º (crédito de ICMS pelo percentual informado na nota)",
}


def custo_efetivo(preco: int, credito_icms: str, regime_comprador: str) -> dict:
    if preco < 0:
        raise ValueError("preço não pode ser negativo")
    icms = pis = cofins = 0
    if regime_comprador in ("lucro_real", "lucro_presumido"):
        icms = arred(preco * pct(credito_icms))
    if regime_comprador == "lucro_real":
        pis = arred((preco - icms) * pct("1,65"))
        cofins = arred((preco - icms) * pct("7,6"))
    elif regime_comprador not in ("lucro_presumido", "simples_nacional"):
        raise ValueError("regime do comprador inválido")
    return {
        "preco": preco,
        "credito_icms": icms,
        "credito_pis": pis,
        "credito_cofins": cofins,
        "custo": preco - icms - pis - cofins,
        "fundamento": FUND[regime_comprador],
    }


def comparar_fornecedores(a: dict, b: dict, regime_comprador: str) -> dict:
    """a/b: {'nome', 'preco' (centavos), 'credito_icms' (percentual texto)}."""
    ca = custo_efetivo(a["preco"], a["credito_icms"], regime_comprador)
    cb = custo_efetivo(b["preco"], b["credito_icms"], regime_comprador)
    melhor = "a" if ca["custo"] < cb["custo"] else "b" if cb["custo"] < ca["custo"] else "empate"
    return {"a": ca, "b": cb, "melhor": melhor, "diferenca": abs(ca["custo"] - cb["custo"])}
