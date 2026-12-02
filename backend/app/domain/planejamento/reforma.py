"""Calendário legal da Reforma Tributária (EC 132/2023; LC 214/2025) aplicado à empresa.

Só lei firme: calcula em R$ apenas o que decorre de fração definida em lei aplicada aos tributos atuais
(ex.: ICMS de 2029 = 90% do ICMS de 2026, mantidas operações e alíquotas). Valores de CBS e IBS dependem
das alíquotas de referência, ainda não fixadas, e ficam como None ("aguardando alíquota de referência").
"""

from __future__ import annotations

from fractions import Fraction

from app.domain.planejamento.regimes import arred

F = Fraction

FRACAO_ICMS = {
    2026: F(1),
    2027: F(1),
    2028: F(1),
    2029: F(9, 10),
    2030: F(8, 10),
    2031: F(7, 10),
    2032: F(6, 10),
    2033: F(0),
}
FRACAO_IBS = {2029: F(1, 10), 2030: F(2, 10), 2031: F(3, 10), 2032: F(4, 10), 2033: F(1)}


def calendario(icms_2026: int, pis_cofins_2026: int) -> list[dict]:
    anos = []
    for ano in range(2026, 2034):
        fr = FRACAO_ICMS[ano]
        if ano == 2026:
            cbs, ibs = "0,9% (teste)", "0,1% (teste)"
            obs = "Destaque em nota; recolhimento dispensado para quem cumpre as obrigações acessórias."
            fund = "LC 214/2025, arts. 343 e 348, § 1º"
        elif ano <= 2028:
            cbs = "Alíquota de referência (a definir) − 0,1 p.p."
            ibs = "0,1% (0,05% estadual + 0,05% municipal)"
            obs = "PIS e COFINS extintos; IPI a zero (exceto ZFM); Imposto Seletivo em vigor."
            fund = "LC 214/2025, arts. 344, 346 e 347; EC 132/2023"
        elif ano <= 2032:
            cbs = "Alíquota de referência (a definir)"
            ibs = f"{int(FRACAO_IBS[ano] * 100)}% da alíquota de referência"
            obs = f"ICMS e ISS a {int(fr * 100)}% das alíquotas atuais."
            fund = "LC 214/2025, arts. 361 a 364, 501 e 508"
        else:
            cbs, ibs = "Alíquota de referência (a definir)", "Integral"
            obs = "ICMS e ISS extintos; modelo novo em vigor pleno."
            fund = "EC 132/2023; LC 214/2025"
        anos.append(
            {
                "ano": ano,
                "pis_cofins": pis_cofins_2026 if ano == 2026 else 0,
                "icms_fracao": f"{int(fr * 100)}%",
                "icms": arred(icms_2026 * fr),
                "cbs": cbs,
                "ibs": ibs,
                "cbs_ibs_valor": None,  # depende de alíquota de referência
                "observacao": obs,
                "fundamento": fund,
            }
        )
    return anos
