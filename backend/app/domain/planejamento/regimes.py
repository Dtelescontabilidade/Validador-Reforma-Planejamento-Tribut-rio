"""Comparativo de regimes para comércio (revenda de mercadorias) — ano-calendário 2026.

Motor determinístico de referência (DEC-006): o porte em `web/simulacao.js` deve produzir
exatamente os mesmos centavos (teste `web/teste/comparar_simulacao.js`).

Aritmética exata: valores em centavos (int), alíquotas como Fraction a partir de texto decimal,
arredondamento meio-para-cima ao centavo em cada tributo (premissa P-ARR; D-08 trata do estoque).

Escopo (decisão do usuário: só lei firme): tributos em vigor em 2026. CBS/IBS de 2027 em diante
dependem de alíquotas de referência ainda não fixadas e NÃO são calculados aqui (ver reforma.py).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from fractions import Fraction

F = Fraction


def pct(s: str) -> Fraction:
    """'0,65' ou '0.65' (percentual) -> Fraction(0.0065)."""
    return F(s.replace(",", ".")) / 100


def arred(x: Fraction) -> int:
    """Arredonda centavos (Fraction) meio-para-cima, para valores >= 0."""
    if x < 0:
        raise ValueError("arred só para valores não negativos")
    return int((2 * x.numerator + x.denominator) // (2 * x.denominator))


def dividir(total: int, partes: int) -> list[int]:
    """Divide centavos em partes iguais; a última recebe a sobra."""
    base = total // partes
    return [base] * (partes - 1) + [total - base * (partes - 1)]


# ---------------------------------------------------------------- parâmetros legais (2026)
FUND = {
    "simples_anexo1": "LC 123/2006, Anexo I (redação da LC 155/2016) e art. 18, §§ 1º e 1º-A",
    "simples_teto": "LC 123/2006, art. 3º, II (R$ 4.800.000,00)",
    "simples_sublimite": "LC 123/2006, arts. 13-A e 19 (sublimite de R$ 3.600.000,00: ICMS fora do DAS)",
    "simples_cpp": "LC 123/2006, art. 13, VI e § 3º (CPP no DAS no Anexo I; dispensa de terceiros)",
    "presumido_limite": "Lei 9.718/1998, art. 13 (R$ 78.000.000,00)",
    "presumido_irpj": "Lei 9.249/1995, art. 15 (8% na revenda) e Lei 9.430/1996, art. 25",
    "presumido_csll": "Lei 9.249/1995, art. 20 (12% na revenda) e Lei 9.430/1996, art. 29",
    "lc224": "LC 224/2025, art. 4º, § 4º, VII e § 5º; Decreto 12.808/2025 (+10% na presunção sobre a receita "
    "acima de R$ 5 mi/ano; CSLL a partir de abr/2026)",
    "irpj": "Lei 9.249/1995, art. 3º (15%) e Lei 9.430/1996, arts. 1º e 4º "
    "(adicional de 10% acima de R$ 60 mil/trimestre)",
    "csll": "Lei 7.689/1988, art. 3º (9%)",
    "pis_cofins_cumulativo": "Lei 9.718/1998, arts. 2º, 3º e 8º; Lei 9.715/1998 (0,65% e 3%)",
    "exclusao_icms": "STF, RE 574.706 (Tema 69): ICMS destacado fora da base do PIS/COFINS",
    "pis_nc": "Lei 10.637/2002, arts. 2º e 3º (1,65%)",
    "cofins_nc": "Lei 10.833/2003, arts. 2º e 3º (7,6%)",
    "credito_sem_icms": "Lei 14.592/2023 (ICMS excluído da base do crédito de PIS/COFINS)",
    "inss": "Lei 8.212/1991, art. 22, I, II e III (20% + RAT; 20% sobre pró-labore) e contribuições a terceiros",
    "icms": "Alíquota interna e crédito médio informados pelo usuário (regra de débito e crédito do ICMS)",
}

# Anexo I — faixas (limite superior da RBT12, alíquota nominal, parcela a deduzir), em centavos
ANEXO_I = [
    (18_000_000, pct("4,00"), 0),
    (36_000_000, pct("7,30"), 594_000),
    (72_000_000, pct("9,50"), 1_386_000),
    (180_000_000, pct("10,70"), 2_250_000),
    (360_000_000, pct("14,30"), 8_730_000),
    (480_000_000, pct("19,00"), 37_800_000),
]
TETO_SIMPLES = 480_000_000
SUBLIMITE = 360_000_000
LIMITE_PRESUMIDO = 7_800_000_000
LIMITE_LC224_ANO = 500_000_000
ADICIONAL_TRIM = 6_000_000  # R$ 60.000,00


@dataclass(frozen=True)
class DadosEmpresa:
    """Valores anuais em centavos; alíquotas como texto percentual ('18' = 18%)."""

    receita_bruta: int
    compras: int  # mercadorias para revenda no ano (premissa: CMV = compras, sem variação de estoque)
    folha_clt: int
    pro_labore: int
    despesas_operacionais: int
    despesas_com_credito: int  # parte das despesas que gera crédito de PIS/COFINS no não cumulativo
    aliquota_icms_saida: str = "18"
    credito_icms_compras: str = "18"
    rat: str = "2"
    terceiros: str = "5,8"
    adicoes_lucro_real: int = 0

    def validar(self) -> None:
        for nome in (
            "receita_bruta",
            "compras",
            "folha_clt",
            "pro_labore",
            "despesas_operacionais",
            "despesas_com_credito",
        ):
            if getattr(self, nome) < 0:
                raise ValueError(f"{nome} não pode ser negativo")
        if self.despesas_com_credito > self.despesas_operacionais:
            raise ValueError("despesas com crédito não podem superar as despesas operacionais")


@dataclass
class Linha:
    tributo: str
    valor: int
    memoria: str
    fundamento: str


@dataclass
class Resultado:
    regime: str
    elegivel: bool
    motivo: str | None = None
    linhas: list[Linha] = field(default_factory=list)
    total: int | None = None  # None quando o regime não é permitido
    lucro_liquido: int | None = None
    alertas: list[str] = field(default_factory=list)

    def fechar(self, d: DadosEmpresa) -> Resultado:
        self.total = sum(linha.valor for linha in self.linhas)
        self.lucro_liquido = (
            d.receita_bruta - d.compras - d.despesas_operacionais - d.folha_clt - d.pro_labore - self.total
        )
        return self


def _icms(d: DadosEmpresa) -> tuple[int, int, int]:
    deb = arred(d.receita_bruta * pct(d.aliquota_icms_saida))
    cred = arred(d.compras * pct(d.credito_icms_compras))
    return deb, cred, max(0, deb - cred)


def _linha_icms(d: DadosEmpresa, alertas: list[str]) -> Linha:
    deb, cred, valor = _icms(d)
    if cred > deb:
        alertas.append(f"ICMS com saldo credor de {cred - deb} centavos no ano (não aproveitado na simulação).")
    return Linha("ICMS", valor, f"débito {deb} − crédito {cred}", FUND["icms"])


def _inss(d: DadosEmpresa) -> Linha:
    taxa = F(20, 100) + pct(d.rat) + pct(d.terceiros)
    v1 = arred(d.folha_clt * taxa)
    v2 = arred(d.pro_labore * F(20, 100))
    return Linha(
        "INSS patronal",
        v1 + v2,
        f"folha × (20% + RAT {d.rat}% + terceiros {d.terceiros}%) = {v1}; pró-labore × 20% = {v2}",
        FUND["inss"],
    )


def simples(d: DadosEmpresa) -> Resultado:
    r = Resultado("simples_nacional", True)
    R = d.receita_bruta
    if R > TETO_SIMPLES:
        return Resultado("simples_nacional", False, f"Receita acima do teto do Simples. {FUND['simples_teto']}")
    if R == 0:
        return r.fechar(d)
    lim, aliq, pd = next(f for f in ANEXO_I if R <= f[0])
    efetiva = (R * aliq - pd) / R  # RBT12 = receita anual (premissa: receita estável)
    das = sum(arred(m * efetiva) for m in dividir(R, 12))
    faixa = ANEXO_I.index((lim, aliq, pd)) + 1
    r.linhas.append(
        Linha(
            "DAS (Anexo I)",
            das,
            f"{faixa}ª faixa: (RBT12 × {aliq * 100}% − PD {pd}) ÷ RBT12, aplicada mês a mês",
            FUND["simples_anexo1"] + "; " + FUND["simples_cpp"],
        )
    )
    if R > SUBLIMITE:
        r.alertas.append("Receita acima do sublimite de R$ 3,6 mi: ICMS recolhido fora do DAS, pelo regime normal.")
        r.linhas.append(_linha_icms(d, r.alertas))
        r.linhas[-1].fundamento = FUND["simples_sublimite"]
    r.alertas.append(
        "Verificar as demais vedações ao Simples (LC 123/2006, art. 17) e a segregação de receitas "
        "monofásicas ou com ST, não modeladas."
    )
    return r.fechar(d)


def presumido(d: DadosEmpresa, ano: int = 2026) -> Resultado:
    R = d.receita_bruta
    if R > LIMITE_PRESUMIDO:
        return Resultado("lucro_presumido", False, f"Receita acima do limite. {FUND['presumido_limite']}")
    r = Resultado("lucro_presumido", True)
    icms = _linha_icms(d, r.alertas)
    deb, _, _ = _icms(d)
    base_pc = R - deb
    pis = arred(base_pc * pct("0,65"))
    cofins = arred(base_pc * pct("3"))
    irpj = csll = 0
    lim_trim = LIMITE_LC224_ANO // 4
    mem_irpj, mem_csll = [], []
    excesso_total = 0
    for q, rq in enumerate(dividir(R, 4), start=1):
        exc = max(0, rq - lim_trim)
        excesso_total += exc
        base_i = arred((rq - exc) * pct("8") + exc * pct("8,8"))
        ir = arred(base_i * pct("15")) + arred(max(0, base_i - ADICIONAL_TRIM) * pct("10"))
        csll_acresc = not (ano == 2026 and q == 1)  # CSLL: acréscimo da LC 224 a partir de abr/2026
        base_c = arred((rq - exc) * pct("12") + exc * (pct("13,2") if csll_acresc else pct("12")))
        cs = arred(base_c * pct("9"))
        irpj += ir
        csll += cs
        mem_irpj.append(f"T{q}: base {base_i} → {ir}")
        mem_csll.append(f"T{q}: base {base_c} → {cs}")
    fund_lc224 = f"; {FUND['lc224']}" if excesso_total else ""
    if excesso_total:
        r.alertas.append(
            "Receita acima de R$ 5 mi/ano: acréscimo de 10% na presunção (LC 224/2025) aplicado ao "
            "excedente. Há decisões judiciais suspendendo o acréscimo para contribuintes específicos."
        )
    r.linhas += [
        Linha(
            "IRPJ",
            irpj,
            "; ".join(mem_irpj) + " (15% + adicional 10% acima de R$ 60 mil/trimestre)",
            FUND["presumido_irpj"] + "; " + FUND["irpj"] + fund_lc224,
        ),
        Linha("CSLL", csll, "; ".join(mem_csll) + " (9%)", FUND["presumido_csll"] + "; " + FUND["csll"] + fund_lc224),
        Linha(
            "PIS",
            pis,
            f"(receita − ICMS destacado {deb}) × 0,65%",
            FUND["pis_cofins_cumulativo"] + "; " + FUND["exclusao_icms"],
        ),
        Linha(
            "COFINS",
            cofins,
            f"(receita − ICMS destacado {deb}) × 3%",
            FUND["pis_cofins_cumulativo"] + "; " + FUND["exclusao_icms"],
        ),
        icms,
        _inss(d),
    ]
    return r.fechar(d)


def real(d: DadosEmpresa) -> Resultado:
    R = d.receita_bruta
    r = Resultado("lucro_real", True)
    icms = _linha_icms(d, r.alertas)
    deb, cred_icms, _ = _icms(d)
    base_deb = R - deb
    base_cred = (d.compras - cred_icms) + d.despesas_com_credito
    linhas_pc = []
    for nome, aliq, fund in (("PIS", "1,65", FUND["pis_nc"]), ("COFINS", "7,6", FUND["cofins_nc"])):
        debito = arred(base_deb * pct(aliq))
        credito = arred(base_cred * pct(aliq))
        if credito > debito:
            r.alertas.append(f"{nome} com saldo credor de {credito - debito} centavos (não aproveitado na simulação).")
        linhas_pc.append(
            Linha(
                nome,
                max(0, debito - credito),
                f"débito {debito} − crédito {credito}",
                fund + "; " + FUND["exclusao_icms"] + "; " + FUND["credito_sem_icms"],
            )
        )
    inss = _inss(d)
    lair = (
        R
        - d.compras
        - d.despesas_operacionais
        - d.folha_clt
        - d.pro_labore
        - inss.valor
        - icms.valor
        - linhas_pc[0].valor
        - linhas_pc[1].valor
        + d.adicoes_lucro_real
    )
    irpj = csll = 0
    mem = []
    for q, lq in enumerate(dividir(lair, 4), start=1):
        base = max(0, lq)
        ir = arred(base * pct("15")) + arred(max(0, base - ADICIONAL_TRIM) * pct("10"))
        cs = arred(base * pct("9"))
        irpj += ir
        csll += cs
        mem.append(f"T{q}: lucro {lq}")
    if lair < 0:
        r.alertas.append("Prejuízo fiscal no período: compensação futura limitada a 30% do lucro (não simulada).")
    r.linhas += [
        Linha(
            "IRPJ",
            irpj,
            f"LAIR {lair} ({'; '.join(mem)}); 15% + adicional 10% acima de R$ 60 mil/trimestre",
            FUND["irpj"],
        ),
        Linha("CSLL", csll, f"LAIR {lair} × 9% por trimestre", FUND["csll"]),
        *linhas_pc,
        icms,
        inss,
    ]
    r.alertas.append(
        "Lucro real trimestral, sem adições/exclusões além das informadas e sem compensação de prejuízos anteriores."
    )
    return r.fechar(d)


def comparar(d: DadosEmpresa, ano: int = 2026) -> dict:
    d.validar()
    if ano != 2026:
        raise ValueError("Simulação disponível para 2026 (tributos em vigor). 2027+ depende de alíquotas da CBS/IBS.")
    resultados = [simples(d), presumido(d, ano), real(d)]
    elegiveis = [r for r in resultados if r.elegivel]
    menor = min(elegiveis, key=lambda r: r.total) if elegiveis else None
    return {
        "ano": ano,
        "resultados": resultados,
        "menor_carga": menor.regime if menor else None,
        "premissas": [
            "Receita, compras e despesas distribuídas igualmente ao longo do ano (RBT12 = receita anual).",
            "CMV igual às compras do ano (sem variação de estoque).",
            "Somente revenda de mercadorias tributadas normalmente (sem monofásico, ST ou alíquota zero).",
            "Arredondamento ao centavo, meio-para-cima, em cada tributo.",
            "FGTS e demais custos iguais em todos os regimes foram desconsiderados.",
        ],
    }
