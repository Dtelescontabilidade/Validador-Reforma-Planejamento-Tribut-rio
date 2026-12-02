"""Motores de planejamento: resultados esperados calculados à mão (memória nos comentários)."""

import pytest

from app.domain.planejamento import EMPRESA_DEMO, FORNECEDORES_DEMO, calendario, comparar, comparar_fornecedores
from app.domain.planejamento.regimes import DadosEmpresa, arred, dividir, presumido, simples


def _por_regime(res):
    return {r.regime: r for r in res["resultados"]}


def _linha(r, tributo):
    return next(linha.valor for linha in r.linhas if linha.tributo == tributo)


def test_arredondamento_meio_para_cima_e_divisao():
    from fractions import Fraction

    assert arred(Fraction(5, 10)) == 1 and arred(Fraction(4, 10)) == 0 and arred(Fraction(15, 10)) == 2
    assert dividir(10, 4) == [2, 2, 2, 4]
    assert dividir(-10, 4) == [-3, -3, -3, -1]  # piso, como no JS


def test_demo_simples():
    # Faixa 5: (3.000.000 × 14,30% − 87.300) ÷ 3.000.000 = 11,39%; 250.000 × 11,39% × 12 = 341.700,00
    s = _por_regime(comparar(EMPRESA_DEMO))["simples_nacional"]
    assert s.elegivel and s.total == 34_170_000
    # Lucro: 3.000.000 − 1.650.000 − 250.000 − 360.000 − 120.000 − 341.700 = 278.300,00
    assert s.lucro_liquido == 27_830_000


def test_demo_presumido():
    p = _por_regime(comparar(EMPRESA_DEMO))["lucro_presumido"]
    assert _linha(p, "ICMS") == 24_300_000  # 540.000 − 297.000
    assert _linha(p, "PIS") == 1_599_000  # (3.000.000 − 540.000) × 0,65%
    assert _linha(p, "COFINS") == 7_380_000  # 2.460.000 × 3%
    assert _linha(p, "IRPJ") == 3_600_000  # 750.000 × 8% = 60.000 × 15% = 9.000 × 4 (sem adicional)
    assert _linha(p, "CSLL") == 3_240_000  # 750.000 × 12% = 90.000 × 9% = 8.100 × 4
    assert _linha(p, "INSS patronal") == 12_408_000  # 360.000 × 27,8% + 120.000 × 20%
    assert p.total == 52_527_000 and p.lucro_liquido == 9_473_000


def test_demo_real():
    r = _por_regime(comparar(EMPRESA_DEMO))["lucro_real"]
    # PIS: 2.460.000 × 1,65% = 40.590 − crédito (1.650.000 − 297.000 + 150.000) × 1,65% = 24.799,50
    assert _linha(r, "PIS") == 1_579_050
    assert _linha(r, "COFINS") == 7_273_200  # 186.960 − 114.228
    # LAIR = 620.000 − 124.080 − 243.000 − 15.790,50 − 72.732 = 164.397,50; 3 × 41.099,37 + 41.099,39
    assert _linha(r, "IRPJ") == 2_465_964  # 6.164,91 × 4
    assert _linha(r, "CSLL") == 1_479_577  # 3.698,94 × 3 + 3.698,95
    assert r.total == 49_505_791 and r.lucro_liquido == 12_494_209


def test_demo_menor_carga_e_premissas():
    res = comparar(EMPRESA_DEMO)
    assert res["menor_carga"] == "simples_nacional" and len(res["premissas"]) == 5


def test_sublimite_icms_fora_do_das():
    d = DadosEmpresa(420_000_000, 231_000_000, 36_000_000, 12_000_000, 25_000_000, 15_000_000)
    s = simples(d)
    # Faixa 6: (4.200.000 × 19% − 378.000) ÷ 4.200.000 = 10% → DAS 420.000,00 + ICMS (756.000 − 415.800)
    assert _linha(s, "DAS (Anexo I)") == 42_000_000 and _linha(s, "ICMS") == 34_020_000
    assert any("sublimite" in a for a in s.alertas)


def test_acima_do_teto_simples_inelegivel():
    d = DadosEmpresa(600_000_000, 330_000_000, 36_000_000, 12_000_000, 25_000_000, 15_000_000)
    assert not simples(d).elegivel


def test_lc224_presuncao_acima_de_5_milhoes_e_csll_a_partir_de_abril():
    d = DadosEmpresa(600_000_000, 330_000_000, 36_000_000, 12_000_000, 25_000_000, 15_000_000)
    p = presumido(d)
    # Trimestre 1.500.000; excedente 250.000. IRPJ: base 100.000 + 22.000 = 122.000 → 18.300 + 6.200 = 24.500 × 4
    assert _linha(p, "IRPJ") == 9_800_000
    # CSLL: T1 sem acréscimo 180.000 × 9% = 16.200; T2–T4 183.000 × 9% = 16.470 × 3
    assert _linha(p, "CSLL") == 6_561_000
    assert any("LC 224" in a for a in p.alertas)


def test_validacao_de_entrada():
    with pytest.raises(ValueError):
        comparar(DadosEmpresa(100, 0, 0, 0, 10, 20))
    with pytest.raises(ValueError):
        comparar(EMPRESA_DEMO, ano=2027)


def test_fornecedores_dependem_do_regime():
    a, b = FORNECEDORES_DEMO
    real = comparar_fornecedores(a, b, "lucro_real")
    assert real["a"]["custo"] == 7_442 and real["b"]["custo"] == 8_099 and real["melhor"] == "a"
    assert comparar_fornecedores(a, b, "lucro_presumido")["melhor"] == "a"  # 82,00 × 89,24
    assert comparar_fornecedores(a, b, "simples_nacional")["melhor"] == "b"  # 100,00 × 92,00


def test_calendario_reforma():
    cal = calendario(icms_2026=24_300_000, pis_cofins_2026=8_979_000)
    por_ano = {c["ano"]: c for c in cal}
    assert [c["ano"] for c in cal] == list(range(2026, 2034))
    assert por_ano[2026]["pis_cofins"] == 8_979_000 and por_ano[2027]["pis_cofins"] == 0
    assert por_ano[2029]["icms"] == 21_870_000 and por_ano[2032]["icms"] == 14_580_000 and por_ano[2033]["icms"] == 0
    assert all(c["cbs_ibs_valor"] is None for c in cal)  # aguardando alíquota de referência
