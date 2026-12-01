"""Enumerações do domínio. Armazenadas como texto (snake_case) no banco."""

from enum import StrEnum


class PapelUsuario(StrEnum):
    ADMIN = "admin"
    GESTOR = "gestor"
    ANALISTA = "analista"
    LEITOR = "leitor"


class NaturezaDado(StrEnum):
    """Regra 5 e Seção 12: separação entre dados reais, parâmetros, premissas e resultados."""

    REAL = "real"
    INFORMADO_USUARIO = "informado_usuario"
    PARAMETRO_LEGAL = "parametro_legal"
    PARAMETRO_ESTIMADO = "parametro_estimado"
    PREMISSA = "premissa"
    CALCULADO = "calculado"
    NAO_CONFIRMADO = "nao_confirmado"


class Confianca(StrEnum):
    """Regra 8: classificação de confiança de todo resultado."""

    CONFIRMADO_FONTE_OFICIAL = "confirmado_fonte_oficial"
    CALCULADO_DOCUMENTOS = "calculado_documentos"
    ESTIMADO = "estimado"
    PENDENTE_VALIDACAO = "pendente_validacao"
    NAO_CONFIRMADO = "nao_confirmado"


class NaturezaParametro(StrEnum):
    LEGAL = "legal"
    ESTIMADO = "estimado"
    PREMISSA = "premissa"


class TipoArquivo(StrEnum):
    EFD_ICMS_IPI = "efd_icms_ipi"
    EFD_CONTRIBUICOES = "efd_contribuicoes"
    ECD = "ecd"
    ECF = "ecf"
    BALANCETE = "balancete"
    INVENTARIO = "inventario"
    DESCONHECIDO = "desconhecido"


class StatusArquivo(StrEnum):
    RECEBIDO = "recebido"
    IDENTIFICADO = "identificado"
    COM_PENDENCIAS = "com_pendencias"
    ERRO = "erro"
    PROCESSANDO = "processando"
    PROCESSADO = "processado"


class Severidade(StrEnum):
    ERRO = "erro"
    ALERTA = "alerta"
    INFO = "info"


class RegimeTributario(StrEnum):
    SIMPLES_NACIONAL = "simples_nacional"
    MEI = "mei"
    LUCRO_PRESUMIDO = "lucro_presumido"
    LUCRO_REAL = "lucro_real"
    LUCRO_ARBITRADO = "lucro_arbitrado"
    IMUNE_ISENTA = "imune_isenta"
    NAO_IDENTIFICADO = "nao_identificado"


class RegimePisCofins(StrEnum):
    CUMULATIVO = "cumulativo"
    NAO_CUMULATIVO = "nao_cumulativo"
    MISTO = "misto"
    NAO_IDENTIFICADO = "nao_identificado"


class ClasseIbsCbsFornecedor(StrEnum):
    """Seção 5.1."""

    NAO_OPTANTE_SIMPLES = "nao_optante_simples"
    SIMPLES_DAS = "simples_das"
    SIMPLES_REGIME_REGULAR = "simples_regime_regular"
    NAO_CONFIRMADA = "nao_confirmada"


class TipoParticipante(StrEnum):
    FORNECEDOR = "fornecedor"
    CLIENTE = "cliente"
    TRANSPORTADOR = "transportador"
    OUTRO = "outro"


class DestinacaoEstoque(StrEnum):
    """Seção 9.2."""

    REVENDA = "revenda"
    MATERIA_PRIMA = "materia_prima"
    PRODUTO_INTERMEDIARIO = "produto_intermediario"
    EMBALAGEM = "embalagem"
    PRODUTO_ACABADO = "produto_acabado"
    USO_CONSUMO = "uso_consumo"
    ATIVO_IMOBILIZADO = "ativo_imobilizado"
    ESTOQUE_TERCEIROS = "estoque_terceiros"
    OUTROS = "outros"
    PENDENTE = "pendente"


class TratamentoPisCofins(StrEnum):
    """Seção 9.3 — tratamento na aquisição."""

    TRIBUTADO = "tributado"
    MONOFASICO = "monofasico"
    SUBSTITUICAO_TRIBUTARIA = "substituicao_tributaria"
    ALIQUOTA_ZERO = "aliquota_zero"
    ISENTO = "isento"
    SUSPENSO = "suspenso"
    NAO_TRIBUTADO = "nao_tributado"
    NAO_INCIDENCIA = "nao_incidencia"
    OUTRO_ESPECIAL = "outro_especial"
    PENDENTE = "pendente"


class Elegibilidade(StrEnum):
    ELEGIVEL = "elegivel"
    NAO_ELEGIVEL = "nao_elegivel"
    PENDENTE = "pendente"


class StatusRevisao(StrEnum):
    """Regra 7: resultado nasce em rascunho e só é aprovado por ação humana."""

    RASCUNHO = "rascunho"
    EM_REVISAO = "em_revisao"
    APROVADO = "aprovado"
    REJEITADO = "rejeitado"


class Tributo(StrEnum):
    ICMS = "icms"
    ICMS_ST = "icms_st"
    IPI = "ipi"
    PIS = "pis"
    COFINS = "cofins"
    IRPJ = "irpj"
    CSLL = "csll"
    ISS = "iss"
    IBS = "ibs"
    CBS = "cbs"
    IS = "is"


class Prioridade(StrEnum):
    ALTA = "alta"
    MEDIA = "media"
    BAIXA = "baixa"


class StatusAcao(StrEnum):
    NAO_INICIADA = "nao_iniciada"
    EM_ANDAMENTO = "em_andamento"
    CONCLUIDA = "concluida"
    CANCELADA = "cancelada"


TODAS = {
    "papel_usuario": PapelUsuario,
    "natureza_dado": NaturezaDado,
    "confianca": Confianca,
    "natureza_parametro": NaturezaParametro,
    "tipo_arquivo": TipoArquivo,
    "status_arquivo": StatusArquivo,
    "severidade": Severidade,
    "regime_tributario": RegimeTributario,
    "regime_pis_cofins": RegimePisCofins,
    "classe_ibs_cbs_fornecedor": ClasseIbsCbsFornecedor,
    "tipo_participante": TipoParticipante,
    "destinacao_estoque": DestinacaoEstoque,
    "tratamento_pis_cofins": TratamentoPisCofins,
    "elegibilidade": Elegibilidade,
    "status_revisao": StatusRevisao,
    "tributo": Tributo,
    "prioridade": Prioridade,
    "status_acao": StatusAcao,
}
