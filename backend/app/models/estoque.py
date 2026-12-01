"""Inventário e créditos da transição (art. 381 da LC 214/2025) — motor implementado na Fase 5."""

import uuid
from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import Boolean, Date, DateTime, ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Aliquota, Base, Monetario, Quantidade, Timestamps, UUIDPk
from app.domain.enums import Confianca, DestinacaoEstoque, Elegibilidade, StatusRevisao, TratamentoPisCofins


class Inventario(UUIDPk, Timestamps, Base):
    __tablename__ = "inventarios"
    empresa_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("empresas.id", ondelete="CASCADE"), index=True
    )
    estabelecimento_cnpj: Mapped[str | None] = mapped_column(String(14))
    data_inventario: Mapped[date] = mapped_column(Date)
    motivo: Mapped[str | None] = mapped_column(String(2))  # MOT_INV do H005
    origem: Mapped[str] = mapped_column(String(40))  # bloco_h | planilha
    arquivo_id: Mapped[uuid.UUID | None] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("arquivos_importados.id", ondelete="SET NULL")
    )
    linha: Mapped[int | None] = mapped_column(Integer)
    registro: Mapped[str | None] = mapped_column(String(4))
    valor_declarado: Mapped[Decimal | None] = mapped_column(Monetario)
    valor_soma_itens: Mapped[Decimal | None] = mapped_column(Monetario)
    pendencias: Mapped[list] = mapped_column(JSONB, default=list)


class ItemInventario(UUIDPk, Base):
    __tablename__ = "itens_inventario"
    inventario_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("inventarios.id", ondelete="CASCADE"), index=True
    )
    produto_id: Mapped[uuid.UUID | None] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("produtos.id", ondelete="SET NULL")
    )
    arquivo_id: Mapped[uuid.UUID | None] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("arquivos_importados.id", ondelete="SET NULL")
    )
    linha: Mapped[int | None] = mapped_column(Integer)
    registro: Mapped[str | None] = mapped_column(String(4))
    codigo_produto: Mapped[str] = mapped_column(String(60))
    descricao: Mapped[str | None] = mapped_column(String(500))
    ncm: Mapped[str | None] = mapped_column(String(8))
    unidade: Mapped[str | None] = mapped_column(String(10))
    quantidade: Mapped[Decimal] = mapped_column(Quantidade)
    valor_unitario: Mapped[Decimal] = mapped_column(Quantidade)
    valor_total: Mapped[Decimal] = mapped_column(Monetario)
    indicador_propriedade: Mapped[str | None] = mapped_column(String(1))  # IND_PROP do H010
    participante_documento: Mapped[str | None] = mapped_column(String(14))
    destinacao_informada: Mapped[str | None] = mapped_column(String(40))
    dados_complementares: Mapped[dict] = mapped_column(JSONB, default=dict)  # campos 11–28 do modelo XLSX


class AnaliseCreditoEstoque(UUIDPk, Timestamps, Base):
    __tablename__ = "analises_credito_estoque"
    empresa_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("empresas.id", ondelete="CASCADE"), index=True
    )
    inventario_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("inventarios.id", ondelete="CASCADE"), index=True
    )
    versao_motor: Mapped[str] = mapped_column(String(20))
    versao_regras: Mapped[str] = mapped_column(String(40))
    premissas: Mapped[list] = mapped_column(JSONB, default=list)
    regime_31_12_2026: Mapped[str | None] = mapped_column(String(40))
    total_estoque: Mapped[Decimal | None] = mapped_column(Monetario)
    total_elegivel: Mapped[Decimal | None] = mapped_column(Monetario)
    total_nao_elegivel: Mapped[Decimal | None] = mapped_column(Monetario)
    total_pendente: Mapped[Decimal | None] = mapped_column(Monetario)
    credito_potencial: Mapped[Decimal | None] = mapped_column(Monetario)
    credito_validado: Mapped[Decimal | None] = mapped_column(Monetario)
    credito_aprovado: Mapped[Decimal | None] = mapped_column(Monetario)
    status_revisao: Mapped[str] = mapped_column(String(40), default=StatusRevisao.RASCUNHO.value)
    revisado_por_id: Mapped[uuid.UUID | None] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("usuarios.id", ondelete="SET NULL")
    )
    revisado_em: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    observacoes_revisao: Mapped[str | None] = mapped_column(Text)


class ItemAnaliseCredito(UUIDPk, Base):
    __tablename__ = "itens_analise_credito"
    # Regra 9: a mesma base não pode ser apropriada duas vezes na mesma hipótese legal
    __table_args__ = (UniqueConstraint("analise_id", "item_inventario_id", "hipotese_legal"),)
    analise_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("analises_credito_estoque.id", ondelete="CASCADE"), index=True
    )
    item_inventario_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("itens_inventario.id", ondelete="CASCADE")
    )
    destinacao: Mapped[str] = mapped_column(String(40), default=DestinacaoEstoque.PENDENTE.value)
    tratamento_aquisicao: Mapped[str] = mapped_column(String(40), default=TratamentoPisCofins.PENDENTE.value)
    importado: Mapped[bool | None] = mapped_column(Boolean)
    hipotese_legal: Mapped[str] = mapped_column(String(60))
    elegibilidade: Mapped[str] = mapped_column(String(40), default=Elegibilidade.PENDENTE.value)
    base_calculo: Mapped[Decimal | None] = mapped_column(Monetario)
    percentual: Mapped[Decimal | None] = mapped_column(Aliquota)
    credito: Mapped[Decimal | None] = mapped_column(Monetario)
    fundamentos: Mapped[list] = mapped_column(JSONB, default=list)
    memoria_calculo: Mapped[dict] = mapped_column(JSONB, default=dict)
    evidencias: Mapped[list] = mapped_column(JSONB, default=list)
    pendencias: Mapped[list] = mapped_column(JSONB, default=list)
    confianca: Mapped[str] = mapped_column(String(40), default=Confianca.PENDENTE_VALIDACAO.value)


class ParcelaCredito(UUIDPk, Base):
    __tablename__ = "parcelas_credito"
    __table_args__ = (UniqueConstraint("analise_id", "numero"),)
    analise_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("analises_credito_estoque.id", ondelete="CASCADE"), index=True
    )
    numero: Mapped[int] = mapped_column(Integer)
    competencia: Mapped[date] = mapped_column(Date)
    valor_parcela: Mapped[Decimal] = mapped_column(Monetario)
    saldo_inicial: Mapped[Decimal] = mapped_column(Monetario)
    valor_utilizado: Mapped[Decimal] = mapped_column(Monetario, default=Decimal("0"))
    saldo_final: Mapped[Decimal] = mapped_column(Monetario)
    prazo_utilizacao: Mapped[date | None] = mapped_column(Date)
    fundamentos: Mapped[list] = mapped_column(JSONB, default=list)
