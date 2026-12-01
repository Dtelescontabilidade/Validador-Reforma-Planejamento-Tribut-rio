import pytest

from app.domain import cnpj


def test_cnpj_numerico_valido():
    assert cnpj.validar("11.222.333/0001-81") == "11222333000181"


def test_cnpj_numerico_dv_errado():
    assert not cnpj.eh_valido("11.222.333/0001-82")


def test_cnpj_alfanumerico_exemplo_rfb():
    assert cnpj.validar("12.ABC.345/01DE-35") == "12ABC34501DE35"


def test_cnpj_alfanumerico_dv_errado():
    assert not cnpj.eh_valido("12.ABC.345/01DE-36")


def test_cnpj_alfanumerico_minusculas_normalizadas():
    assert cnpj.validar("12.abc.345/01de-35") == "12ABC34501DE35"


def test_dv_nao_pode_ser_letra():
    assert not cnpj.eh_valido("12ABC34501DE3A")


def test_sequencia_repetida_rejeitada():
    assert not cnpj.eh_valido("00000000000000")
    assert not cnpj.eh_valido("11111111111111")


@pytest.mark.parametrize("valor", ["", "123", "112223330001811", "11.222.333/0001"])
def test_tamanho_invalido(valor):
    assert not cnpj.eh_valido(valor)


def test_caractere_especial_rejeitado():
    assert not cnpj.eh_valido("11222333000#81")


def test_formatar():
    assert cnpj.formatar("11222333000181") == "11.222.333/0001-81"
    assert cnpj.formatar("12ABC34501DE35") == "12.ABC.345/01DE-35"


def test_raiz_e_matriz():
    assert cnpj.raiz("11222333000262") == "11222333"
    assert cnpj.eh_matriz("11222333000181")
    assert not cnpj.eh_matriz("11222333000262")


def test_calcular_dv_compativel_com_algoritmo_tradicional():
    assert cnpj.calcular_dv("112223330001") == "81"
