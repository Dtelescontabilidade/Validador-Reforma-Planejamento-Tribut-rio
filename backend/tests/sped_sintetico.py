"""Gerador de arquivos SPED sintéticos (dados fictícios) com Bloco 9 coerente.

Usado só para testar a identificação estrutural. Não substitui arquivos reais anonimizados
(exigidos pelos critérios de aceite da Fase 3).
"""

from collections import Counter

from app.domain import cnpj as cnpj_mod

CNPJ_FICTICIO = "11222333000181"  # DV válido, fictício
CNPJ_FILIAL = "11222333000262"
CNPJ_ALFA = "12ABC34501DE35"  # exemplo publicado pela RFB


def _fechar(linhas: list[str]) -> str:
    """Acrescenta 9001, 9900 (inclusive dos próprios 9900, 9990 e 9999), 9990 e 9999."""
    regs = Counter(linha.split("|")[1] for linha in linhas)
    tipos = sorted(set(regs) | {"9001", "9900", "9990", "9999"})
    corpo_9 = ["|9001|0|"]
    regs["9001"] = 1
    regs["9990"] = 1
    regs["9999"] = 1
    regs["9900"] = len(tipos)
    corpo_9 += [f"|9900|{t}|{regs[t]}|" for t in tipos]
    qtd_bloco9 = len(corpo_9) + 2  # + 9990 + 9999
    corpo_9.append(f"|9990|{qtd_bloco9}|")
    total = len(linhas) + qtd_bloco9
    corpo_9.append(f"|9999|{total}|")
    return "\r\n".join(linhas + corpo_9) + "\r\n"


def efd_icms_ipi(
    cnpj: str = CNPJ_FICTICIO,
    versao: str = "019",
    fin: str = "0",
    ini: str = "01122026",
    fim: str = "31122026",
    nome: str = "EMPRESA FICTÍCIA LTDA",
) -> str:
    linhas = [
        f"|0000|{versao}|{fin}|{ini}|{fim}|{nome}|{cnpj}||SP|123456789012|3550308||||A|0|",
        "|0001|0|",
        "|0005|FICTICIA|01001000|RUA TESTE|1||CENTRO|1133334444|||",
        "|0150|F001|FORNECEDOR FICTÍCIO|01058|11444777000161||||3550308||RUA X|1||CENTRO|",
        "|0190|UN|UNIDADE|",
        "|0200|P001|PRODUTO TESTE|||UN|00|22030000||||",
        "|0990|7|",
        "|C001|0|",
        "|C100|0|1|F001|55|00|1|123|||01122026|01122026|100,00|0|0|0|100,00|9|0|0|0|0|0|0|0|0|0|0|0|0|",
        "|C990|3|",
        "|H001|0|",
        "|H005|31122026|100,00|01|",
        "|H010|P001|UN|10|10,00|100,00|0||||100,00|",
        "|H990|4|",
    ]
    return _fechar(linhas)


def efd_contribuicoes(cnpj: str = CNPJ_FICTICIO, versao: str = "006", tipo_escrit: str = "0") -> str:
    linhas = [
        f"|0000|{versao}|{tipo_escrit}|||01122026|31122026|EMPRESA FICTÍCIA LTDA|{cnpj}|SP|3550308||00|0|",
        "|0001|0|",
        "|0110|1|1|1||",
        f"|0140||EMPRESA FICTÍCIA LTDA|{cnpj}|SP||3550308|||",
        "|0990|5|",
        "|M001|0|",
        "|M990|2|",
    ]
    return _fechar(linhas)


def ecd(cnpj: str = CNPJ_FICTICIO, versao: str = "9.00") -> str:
    linhas = [
        f"|0000|LECD|01012026|31122026|EMPRESA FICTÍCIA LTDA|{cnpj}|SP||3550308||0|0|1|0||0|0|||N|N|0|0|1|",
        "|0001|0|",
        "|0990|3|",
        "|I001|0|",
        f"|I010|G|{versao}|",
        "|I050|01012026|01|S|1|1||ATIVO|",
        "|I990|4|",
    ]
    return _fechar(linhas)


def ecf(cnpj: str = CNPJ_FICTICIO, versao: str = "0011", retif: str = "N") -> str:
    linhas = [
        f"|0000|LECF|{versao}|{cnpj}|EMPRESA FICTÍCIA LTDA|0|0|||01012025|31122025|{retif}||0||",
        "|0001|0|",
        "|0010||N|N|1|A|01|RRRR|||||||",
        "|0990|4|",
    ]
    return _fechar(linhas)


def remover_linha(conteudo: str, prefixo: str) -> str:
    linhas = conteudo.split("\r\n")
    for i, linha in enumerate(linhas):
        if linha.startswith(prefixo):
            del linhas[i]
            break
    return "\r\n".join(linhas)


def truncar_antes_do_9999(conteudo: str) -> str:
    return "\r\n".join(linha for linha in conteudo.split("\r\n") if not linha.startswith("|9999|")) + "\r\n"


assert cnpj_mod.eh_valido(CNPJ_FICTICIO) and cnpj_mod.eh_valido(CNPJ_FILIAL) and cnpj_mod.eh_valido(CNPJ_ALFA)
