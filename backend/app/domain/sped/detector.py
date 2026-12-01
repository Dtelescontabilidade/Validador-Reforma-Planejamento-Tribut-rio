"""Identificação de arquivos SPED e conferência estrutural do Bloco 9.

Domínio puro: não acessa banco. Lê o arquivo em fluxo (linha a linha, em binário), de modo que
arquivos com milhões de linhas não são carregados em memória.

Identifica: tipo (EFD ICMS/IPI, EFD-Contribuições, ECD, ECF), CNPJ, período, versão do leiaute,
finalidade, nome e UF; conta os registros e confere contra 9900 (quantidade por registro) e
9999 (total de linhas). Conteúdo após o 9999 (assinatura digital do PVA) é ignorado.

A interpretação completa de cada registro é da Fase 3; aqui só se lê o necessário para identificar.
"""

from __future__ import annotations

import hashlib
from collections import Counter
from dataclasses import asdict, dataclass, field
from datetime import date
from pathlib import Path

from app.domain import cnpj as cnpj_mod
from app.domain.enums import Severidade, TipoArquivo


@dataclass
class Pendencia:
    codigo: str
    mensagem: str
    severidade: str = Severidade.ERRO.value
    linha: int | None = None


@dataclass
class ResultadoIdentificacao:
    tipo: str = TipoArquivo.DESCONHECIDO.value
    cnpj: str | None = None
    nome: str | None = None
    uf: str | None = None
    data_inicial: date | None = None
    data_final: date | None = None
    versao_leiaute: str | None = None
    finalidade: str | None = None
    codificacao: str | None = None
    sha256: str | None = None
    tamanho_bytes: int = 0
    total_linhas: int = 0
    contagem_registros: dict[str, int] = field(default_factory=dict)
    cabecalho: dict[str, str] = field(default_factory=dict)
    pendencias: list[Pendencia] = field(default_factory=list)

    @property
    def tem_erro(self) -> bool:
        return any(p.severidade == Severidade.ERRO.value for p in self.pendencias)

    def pendencias_dict(self) -> list[dict]:
        return [asdict(p) for p in self.pendencias]


# Campos do registro 0000 por leiaute (índice após split por "|", com campo 0 vazio e 1 = "0000")
_CAMPOS_0000 = {
    TipoArquivo.EFD_ICMS_IPI: {
        "versao": 2,
        "finalidade": 3,
        "dt_ini": 4,
        "dt_fin": 5,
        "nome": 6,
        "cnpj": 7,
        "uf": 9,
    },
    TipoArquivo.EFD_CONTRIBUICOES: {
        "versao": 2,
        "finalidade": 3,
        "dt_ini": 6,
        "dt_fin": 7,
        "nome": 8,
        "cnpj": 9,
        "uf": 10,
    },
    TipoArquivo.ECD: {"dt_ini": 3, "dt_fin": 4, "nome": 5, "cnpj": 6, "uf": 7, "finalidade": 14},
    TipoArquivo.ECF: {
        "versao": 3,
        "cnpj": 4,
        "nome": 5,
        "dt_ini": 10,
        "dt_fin": 11,
        "finalidade": 12,
    },
}

_MAX_PENDENCIAS_POR_TIPO = 50

_NOMES_FINALIDADE = {
    TipoArquivo.EFD_ICMS_IPI: {"0": "original", "1": "retificadora"},
    TipoArquivo.EFD_CONTRIBUICOES: {"0": "original", "1": "retificadora"},
    TipoArquivo.ECD: {"0": "original", "1": "substituta"},
    TipoArquivo.ECF: {"N": "original", "S": "retificadora", "F": "original_com_mudanca_forma_tributacao"},
}


def _data(valor: str | None) -> date | None:
    if not valor or len(valor) != 8 or not valor.isdigit():
        return None
    try:
        return date(int(valor[4:]), int(valor[2:4]), int(valor[:2]))
    except ValueError:
        return None


def _decodificar(linha: bytes, cod: list[str]) -> str:
    """Decodifica a linha; começa em UTF-8 e cai para Latin-1 na primeira falha (definitiva)."""
    if cod[0] == "utf-8":
        try:
            return linha.decode("utf-8")
        except UnicodeDecodeError:
            cod[0] = "latin-1"
    return linha.decode("latin-1")


def _tipo_pelo_0000(campos: list[str]) -> TipoArquivo:
    def g(i: int) -> str:
        return campos[i] if len(campos) > i else ""

    if g(2) == "LECD":
        return TipoArquivo.ECD
    if g(2) == "LECF":
        return TipoArquivo.ECF
    # EFD ICMS/IPI: |0000|COD_VER|COD_FIN|DT_INI|DT_FIN|...
    if _data(g(4)) and _data(g(5)):
        return TipoArquivo.EFD_ICMS_IPI
    # EFD-Contribuições: |0000|COD_VER|TIPO_ESCRIT|IND_SIT_ESP|NUM_REC_ANT|DT_INI|DT_FIN|...
    if _data(g(6)) and _data(g(7)):
        return TipoArquivo.EFD_CONTRIBUICOES
    return TipoArquivo.DESCONHECIDO


def identificar(caminho: str | Path) -> ResultadoIdentificacao:
    r = ResultadoIdentificacao()
    hasher = hashlib.sha256()
    contagem: Counter[str] = Counter()
    declarado_9900: dict[str, int] = {}
    total_9999: int | None = None
    linha_9999: int | None = None
    cod = ["utf-8"]
    campos_0000: list[str] | None = None
    tipo = TipoArquivo.DESCONHECIDO
    n = 0
    fora_padrao = 0
    apos_9999_conteudo = False

    with open(caminho, "rb") as f:
        for bruta in f:
            hasher.update(bruta)
            r.tamanho_bytes += len(bruta)
            if linha_9999 is not None:
                if bruta.strip():
                    apos_9999_conteudo = True
                continue
            if n == 0 and bruta.startswith(b"\xef\xbb\xbf"):
                bruta = bruta[3:]
                r.cabecalho["bom"] = "utf-8"
            texto = _decodificar(bruta, cod).rstrip("\r\n")
            if not texto.strip():
                continue
            n += 1
            if not texto.startswith("|"):
                fora_padrao += 1
                if fora_padrao <= _MAX_PENDENCIAS_POR_TIPO:
                    r.pendencias.append(Pendencia("LINHA_FORA_PADRAO", "Linha não inicia com '|'", linha=n))
                continue
            campos = texto.split("|")
            reg = campos[1] if len(campos) > 1 else ""
            contagem[reg] += 1

            if n == 1:
                if reg != "0000":
                    r.pendencias.append(Pendencia("SEM_0000", "Primeira linha não é o registro 0000", linha=1))
                else:
                    campos_0000 = campos
                    tipo = _tipo_pelo_0000(campos)
            elif reg == "I010" and tipo == TipoArquivo.ECD and len(campos) > 3:
                r.versao_leiaute = campos[3]
            elif reg == "9900" and len(campos) > 3:
                try:
                    declarado_9900[campos[2]] = int(campos[3])
                except ValueError:
                    r.pendencias.append(Pendencia("9900_INVALIDO", "Quantidade não numérica no 9900", linha=n))
            elif reg == "9999":
                linha_9999 = n
                try:
                    total_9999 = int(campos[2])
                except (IndexError, ValueError):
                    r.pendencias.append(Pendencia("9999_INVALIDO", "Total de linhas inválido no 9999", linha=n))

    r.sha256 = hasher.hexdigest()
    r.codificacao = cod[0]
    r.total_linhas = n
    r.contagem_registros = dict(contagem)
    r.tipo = tipo.value

    if fora_padrao > _MAX_PENDENCIAS_POR_TIPO:
        r.pendencias.append(
            Pendencia("LINHA_FORA_PADRAO_TOTAL", f"{fora_padrao} linhas não iniciam com '|' (listadas as primeiras)")
        )
    if campos_0000 is None and not any(p.codigo == "SEM_0000" for p in r.pendencias):
        r.pendencias.insert(0, Pendencia("SEM_0000", "Registro 0000 não encontrado na primeira linha", linha=1))

    if tipo == TipoArquivo.DESCONHECIDO:
        if campos_0000 is not None:
            r.pendencias.append(Pendencia("TIPO_NAO_IDENTIFICADO", "Registro 0000 não corresponde a leiaute conhecido"))
        return r

    mapa = _CAMPOS_0000[tipo]

    def campo(nome: str) -> str | None:
        i = mapa.get(nome)
        if i is None or campos_0000 is None or len(campos_0000) <= i:
            return None
        return campos_0000[i].strip() or None

    r.nome = campo("nome")
    r.uf = campo("uf")
    r.data_inicial = _data(campo("dt_ini"))
    r.data_final = _data(campo("dt_fin"))
    if tipo != TipoArquivo.ECD:
        r.versao_leiaute = campo("versao")
    fin = campo("finalidade")
    r.finalidade = _NOMES_FINALIDADE.get(tipo, {}).get(fin or "", fin)
    r.cabecalho.update({k: v for k in mapa if (v := campo(k)) is not None})

    bruto_cnpj = campo("cnpj")
    if not bruto_cnpj:
        r.pendencias.append(Pendencia("CNPJ_AUSENTE", "CNPJ não informado no 0000"))
    elif not cnpj_mod.eh_valido(bruto_cnpj):
        r.pendencias.append(Pendencia("CNPJ_INVALIDO", f"CNPJ {bruto_cnpj} com dígito verificador inválido"))
    else:
        r.cnpj = cnpj_mod.validar(bruto_cnpj)

    if not r.data_inicial or not r.data_final:
        r.pendencias.append(Pendencia("PERIODO_INVALIDO", "Período do 0000 ausente ou inválido"))
    elif r.data_final < r.data_inicial:
        r.pendencias.append(Pendencia("PERIODO_INVERTIDO", "Data final anterior à inicial"))
    if not r.versao_leiaute:
        r.pendencias.append(Pendencia("VERSAO_AUSENTE", "Versão do leiaute não identificada", Severidade.ALERTA.value))

    # Conferência estrutural do Bloco 9
    if linha_9999 is None:
        r.pendencias.append(Pendencia("SEM_9999", "Registro 9999 ausente: arquivo possivelmente truncado"))
    elif total_9999 is not None and total_9999 != n:
        r.pendencias.append(
            Pendencia("9999_DIVERGENTE", f"9999 declara {total_9999} linhas; arquivo tem {n}", linha=linha_9999)
        )
    if not declarado_9900:
        r.pendencias.append(Pendencia("SEM_9900", "Registros 9900 ausentes"))
    else:
        for reg in sorted(set(contagem) | set(declarado_9900)):
            dec, real = declarado_9900.get(reg), contagem.get(reg, 0)
            if dec is None:
                r.pendencias.append(Pendencia("9900_SEM_REGISTRO", f"Registro {reg} ({real} linhas) sem 9900"))
            elif dec != real:
                r.pendencias.append(
                    Pendencia("9900_DIVERGENTE", f"Registro {reg}: 9900 declara {dec}, arquivo tem {real}")
                )
    if apos_9999_conteudo:
        r.cabecalho["conteudo_apos_9999"] = "ignorado (assinatura digital)"
    return r
