from datetime import date

from app.domain.sped import identificar
from tests import sped_sintetico as s


def _arq(tmp_path, conteudo, nome="a.txt", enc="latin-1", bom=False):
    p = tmp_path / nome
    dados = conteudo.encode(enc)
    if bom:
        dados = b"\xef\xbb\xbf" + dados
    p.write_bytes(dados)
    return p


def _codigos(r):
    return {p.codigo for p in r.pendencias}


def test_efd_icms_ipi(tmp_path):
    r = identificar(_arq(tmp_path, s.efd_icms_ipi()))
    assert r.tipo == "efd_icms_ipi"
    assert r.cnpj == s.CNPJ_FICTICIO
    assert (r.data_inicial, r.data_final) == (date(2026, 12, 1), date(2026, 12, 31))
    assert r.versao_leiaute == "019" and r.finalidade == "original" and r.uf == "SP"
    assert r.contagem_registros["H010"] == 1
    assert r.pendencias == []


def test_efd_icms_ipi_retificadora(tmp_path):
    assert identificar(_arq(tmp_path, s.efd_icms_ipi(fin="1"))).finalidade == "retificadora"


def test_efd_contribuicoes(tmp_path):
    r = identificar(_arq(tmp_path, s.efd_contribuicoes()))
    assert r.tipo == "efd_contribuicoes" and r.cnpj == s.CNPJ_FICTICIO
    assert r.versao_leiaute == "006" and r.data_final == date(2026, 12, 31)
    assert r.pendencias == []


def test_ecd_versao_pelo_i010(tmp_path):
    r = identificar(_arq(tmp_path, s.ecd(versao="9.00")))
    assert r.tipo == "ecd" and r.versao_leiaute == "9.00"
    assert r.data_inicial == date(2026, 1, 1) and r.pendencias == []


def test_ecf(tmp_path):
    r = identificar(_arq(tmp_path, s.ecf(retif="S")))
    assert r.tipo == "ecf" and r.versao_leiaute == "0011" and r.finalidade == "retificadora"
    assert r.data_final == date(2025, 12, 31) and r.pendencias == []


def test_utf8_com_bom(tmp_path):
    r = identificar(_arq(tmp_path, s.efd_icms_ipi(), enc="utf-8", bom=True))
    assert r.tipo == "efd_icms_ipi" and r.codificacao == "utf-8" and r.pendencias == []
    assert r.nome == "EMPRESA FICTÍCIA LTDA"


def test_assinatura_apos_9999_ignorada(tmp_path):
    p = tmp_path / "ass.txt"
    p.write_bytes(s.ecd().encode("latin-1") + b"SBRCAAAA\x00\x01\x02assinatura-binaria\xff\xfe")
    r = identificar(p)
    assert r.pendencias == [] and "conteudo_apos_9999" in r.cabecalho


def test_cnpj_invalido_no_0000(tmp_path):
    r = identificar(_arq(tmp_path, s.efd_icms_ipi(cnpj="11222333000182")))
    assert r.cnpj is None and "CNPJ_INVALIDO" in _codigos(r)


def test_cnpj_alfanumerico_no_0000(tmp_path):
    r = identificar(_arq(tmp_path, s.efd_icms_ipi(cnpj=s.CNPJ_ALFA)))
    assert r.cnpj == s.CNPJ_ALFA and r.pendencias == []


def test_arquivo_truncado(tmp_path):
    r = identificar(_arq(tmp_path, s.truncar_antes_do_9999(s.efd_icms_ipi())))
    assert "SEM_9999" in _codigos(r)


def test_linha_removida_diverge_do_9900_e_9999(tmp_path):
    r = identificar(_arq(tmp_path, s.remover_linha(s.efd_icms_ipi(), "|C100|")))
    assert {"9900_DIVERGENTE", "9999_DIVERGENTE"} <= _codigos(r)


def test_arquivo_desconhecido_e_hash_estavel(tmp_path):
    p = _arq(tmp_path, "isto não é um SPED\nlinha 2\n")
    r1, r2 = identificar(p), identificar(p)
    assert r1.tipo == "desconhecido" and r1.sha256 == r2.sha256 and len(r1.sha256) == 64
    assert "SEM_0000" in _codigos(r1)
