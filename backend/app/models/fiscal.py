"""Participantes, produtos, documentos fiscais e apurações (populados a partir da Fase 3)."""

import uuid
from datetime import date
from decimal import Decimal

from sqlalchemy import Date, ForeignKey, Index, Integer, String, Text, UniqueConstraint
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Aliquota, Base, Monetario, Quantidade, Timestamps, UUIDPk
from app.domain.enums import ClasseIbsCbsFornecedor, Confianca, StatusRevisao


def _fk_empresa() -> Mapped[uuid.UUID]:
    return mapped_column(PG_UUID(as_uuid=True), ForeignKey("empresas.id", ondelete="CASCADE"), index=True)


def _fk_arquivo() -> Mapped[uuid.UUID | None]:
    return mapped_column(PG_UUID(as_uuid=True), ForeignKey("arquivos_importados.id", ondelete="SET NULL"))


class Participante(UUIDPk, Timestamps, Base):
    __tablename__ = "participantes"
    __table_args__ = (UniqueConstraint("empresa_id", "documento"),)
    empresa_id: Mapped[uuid.UUID] = _fk_empresa()
    documento: Mapped[str] = mapped_column(String(14))  # CNPJ ou CPF
    nome: Mapped[str | None] = mapped_column(String(300))
    tipos: Mapped[list] = mapped_column(JSONB, default=list)  # fornecedor, cliente, transportador, outro
    codigos_origem: Mapped[list] = mapped_column(JSONB, default=list)  # COD_PART por arquivo
    uf: Mapped[str | None] = mapped_column(String(2))
    codigo_municipio_ibge: Mapped[str | None] = mapped_column(String(7))
    cnae_principal: Mapped[str | None] = mapped_column(String(7))
    situacao_cadastral: Mapped[str | None] = mapped_column(String(40))
    optante_simples: Mapped[bool | None] = mapped_column()
    situacao_ibs_cbs: Mapped[str] = mapped_column(String(40), default=ClasseIbsCbsFornecedor.NAO_CONFIRMADA.value)
    situacao_ibs_cbs_vigencia_inicio: Mapped[date | None] = mapped_column(Date)
    situacao_ibs_cbs_vigencia_fim: Mapped[date | None] = mapped_column(Date)
    consulta_externa_id: Mapped[uuid.UUID | None] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("consultas_externas.id", ondelete="SET NULL")
    )
    confianca: Mapped[str] = mapped_column(String(40), default=Confianca.NAO_CONFIRMADO.value)


class Produto(UUIDPk, Timestamps, Base):
    __tablename__ = "produtos"
    __table_args__ = (UniqueConstraint("empresa_id", "codigo"),)
    empresa_id: Mapped[uuid.UUID] = _fk_empresa()
    codigo: Mapped[str] = mapped_column(String(60))
    descricao: Mapped[str] = mapped_column(String(500))
    ncm: Mapped[str | None] = mapped_column(String(8), index=True)
    cest: Mapped[str | None] = mapped_column(String(7))
    ex_tipi: Mapped[str | None] = mapped_column(String(3))
    unidade: Mapped[str | None] = mapped_column(String(10))
    codigo_barras: Mapped[str | None] = mapped_column(String(20))
    tipo_item: Mapped[str | None] = mapped_column(String(2))  # TIPO_ITEM do 0200
    origem_dados: Mapped[list] = mapped_column(JSONB, default=list)  # [{arquivo_id, linha, registro}]
    divergencias_cadastro: Mapped[list] = mapped_column(JSONB, default=list)


class ClassificacaoTributariaProduto(UUIDPk, Timestamps, Base):
    __tablename__ = "classificacoes_tributarias_produto"
    produto_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("produtos.id", ondelete="CASCADE"), index=True
    )
    tributo: Mapped[str] = mapped_column(String(40))
    tratamento: Mapped[str] = mapped_column(String(40))
    vigencia_inicio: Mapped[date] = mapped_column(Date)
    vigencia_fim: Mapped[date | None] = mapped_column(Date)
    regra_id: Mapped[uuid.UUID | None] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("regras_tributarias.id", ondelete="SET NULL")
    )
    fundamentos: Mapped[list] = mapped_column(JSONB, default=list)
    condicoes: Mapped[str | None] = mapped_column(Text)
    pendencias: Mapped[list] = mapped_column(JSONB, default=list)
    confianca: Mapped[str] = mapped_column(String(40), default=Confianca.PENDENTE_VALIDACAO.value)
    status_revisao: Mapped[str] = mapped_column(String(40), default=StatusRevisao.RASCUNHO.value)


class DocumentoFiscal(UUIDPk, Base):
    """C100 / A100. Alto volume: sem timestamps; candidata a particionamento por ano."""

    __tablename__ = "documentos_fiscais"
    __table_args__ = (Index("ix_documentos_fiscais_empresa_data", "empresa_id", "data_documento"),)
    empresa_id: Mapped[uuid.UUID] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("empresas.id", ondelete="CASCADE"))
    estabelecimento_cnpj: Mapped[str] = mapped_column(String(14))
    participante_id: Mapped[uuid.UUID | None] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("participantes.id", ondelete="SET NULL")
    )
    arquivo_id: Mapped[uuid.UUID | None] = _fk_arquivo()
    linha: Mapped[int | None] = mapped_column(Integer)
    registro: Mapped[str] = mapped_column(String(4))
    indicador_operacao: Mapped[str] = mapped_column(String(1))  # 0 entrada, 1 saída
    modelo: Mapped[str | None] = mapped_column(String(2))
    serie: Mapped[str | None] = mapped_column(String(3))
    numero: Mapped[str | None] = mapped_column(String(9))
    chave_acesso: Mapped[str | None] = mapped_column(String(44), index=True)
    situacao: Mapped[str | None] = mapped_column(String(2))
    data_documento: Mapped[date | None] = mapped_column(Date)
    data_entrada_saida: Mapped[date | None] = mapped_column(Date)
    valor_total: Mapped[Decimal | None] = mapped_column(Monetario)
    valores: Mapped[dict] = mapped_column(JSONB, default=dict)


class ItemDocumentoFiscal(UUIDPk, Base):
    """C170 / A170."""

    __tablename__ = "itens_documento_fiscal"
    documento_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("documentos_fiscais.id", ondelete="CASCADE"), index=True
    )
    produto_id: Mapped[uuid.UUID | None] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("produtos.id", ondelete="SET NULL"), index=True
    )
    arquivo_id: Mapped[uuid.UUID | None] = _fk_arquivo()
    linha: Mapped[int | None] = mapped_column(Integer)
    registro: Mapped[str] = mapped_column(String(4))
    numero_item: Mapped[int | None] = mapped_column(Integer)
    quantidade: Mapped[Decimal | None] = mapped_column(Quantidade)
    unidade: Mapped[str | None] = mapped_column(String(10))
    valor_item: Mapped[Decimal | None] = mapped_column(Monetario)
    valor_desconto: Mapped[Decimal | None] = mapped_column(Monetario)
    cfop: Mapped[str | None] = mapped_column(String(4), index=True)
    cst_icms: Mapped[str | None] = mapped_column(String(3))
    cst_ipi: Mapped[str | None] = mapped_column(String(2))
    cst_pis: Mapped[str | None] = mapped_column(String(2))
    cst_cofins: Mapped[str | None] = mapped_column(String(2))
    base_icms: Mapped[Decimal | None] = mapped_column(Monetario)
    aliquota_icms: Mapped[Decimal | None] = mapped_column(Aliquota)
    valor_icms: Mapped[Decimal | None] = mapped_column(Monetario)
    base_icms_st: Mapped[Decimal | None] = mapped_column(Monetario)
    valor_icms_st: Mapped[Decimal | None] = mapped_column(Monetario)
    valor_ipi: Mapped[Decimal | None] = mapped_column(Monetario)
    base_pis: Mapped[Decimal | None] = mapped_column(Monetario)
    aliquota_pis: Mapped[Decimal | None] = mapped_column(Aliquota)
    valor_pis: Mapped[Decimal | None] = mapped_column(Monetario)
    base_cofins: Mapped[Decimal | None] = mapped_column(Monetario)
    aliquota_cofins: Mapped[Decimal | None] = mapped_column(Aliquota)
    valor_cofins: Mapped[Decimal | None] = mapped_column(Monetario)
    natureza_base_credito: Mapped[str | None] = mapped_column(String(2))


class Apuracao(UUIDPk, Timestamps, Base):
    """E110, E200/E210, E500/E510, M200/M600, N500–N660."""

    __tablename__ = "apuracoes"
    __table_args__ = (Index("ix_apuracoes_empresa_tributo_periodo", "empresa_id", "tributo", "data_inicial"),)
    empresa_id: Mapped[uuid.UUID] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("empresas.id", ondelete="CASCADE"))
    arquivo_id: Mapped[uuid.UUID | None] = _fk_arquivo()
    linha: Mapped[int | None] = mapped_column(Integer)
    registro: Mapped[str] = mapped_column(String(4))
    tributo: Mapped[str] = mapped_column(String(40))
    estabelecimento_cnpj: Mapped[str | None] = mapped_column(String(14))
    uf: Mapped[str | None] = mapped_column(String(2))
    data_inicial: Mapped[date] = mapped_column(Date)
    data_final: Mapped[date] = mapped_column(Date)
    valor_a_recolher: Mapped[Decimal | None] = mapped_column(Monetario)
    saldo_credor: Mapped[Decimal | None] = mapped_column(Monetario)
    valores: Mapped[dict] = mapped_column(JSONB, default=dict)
