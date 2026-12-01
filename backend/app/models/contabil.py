"""Plano de contas e saldos (ECD I050/I051/I150/I155 e balancetes) — populados na Fase 3."""

import uuid
from datetime import date
from decimal import Decimal

from sqlalchemy import Date, ForeignKey, Index, Integer, String, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base, Monetario, Timestamps, UUIDPk


class ContaContabil(UUIDPk, Timestamps, Base):
    __tablename__ = "contas_contabeis"
    __table_args__ = (UniqueConstraint("empresa_id", "codigo", "vigencia_inicio"),)
    empresa_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("empresas.id", ondelete="CASCADE"), index=True
    )
    codigo: Mapped[str] = mapped_column(String(60))
    descricao: Mapped[str] = mapped_column(String(300))
    tipo: Mapped[str] = mapped_column(String(1))  # S sintética, A analítica
    nivel: Mapped[int | None] = mapped_column(Integer)
    codigo_superior: Mapped[str | None] = mapped_column(String(60))
    natureza: Mapped[str | None] = mapped_column(String(2))  # COD_NAT do I050
    codigo_referencial: Mapped[str | None] = mapped_column(String(60))
    grupo_padrao: Mapped[str | None] = mapped_column(String(60))  # mapeamento entre planos diferentes
    vigencia_inicio: Mapped[date] = mapped_column(Date)
    arquivo_id: Mapped[uuid.UUID | None] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("arquivos_importados.id", ondelete="SET NULL")
    )
    linha: Mapped[int | None] = mapped_column(Integer)


class SaldoContabil(UUIDPk, Base):
    __tablename__ = "saldos_contabeis"
    __table_args__ = (Index("ix_saldos_contabeis_conta_periodo", "conta_id", "data_inicial"),)
    conta_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("contas_contabeis.id", ondelete="CASCADE")
    )
    centro_custo: Mapped[str | None] = mapped_column(String(60))
    data_inicial: Mapped[date] = mapped_column(Date)
    data_final: Mapped[date] = mapped_column(Date)
    saldo_inicial: Mapped[Decimal] = mapped_column(Monetario)
    natureza_saldo_inicial: Mapped[str] = mapped_column(String(1))  # D/C
    debitos: Mapped[Decimal] = mapped_column(Monetario)
    creditos: Mapped[Decimal] = mapped_column(Monetario)
    saldo_final: Mapped[Decimal] = mapped_column(Monetario)
    natureza_saldo_final: Mapped[str] = mapped_column(String(1))
    fonte: Mapped[str] = mapped_column(String(40))  # ecd_i155 | balancete_mensal | balancete_acumulado
    arquivo_id: Mapped[uuid.UUID | None] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("arquivos_importados.id", ondelete="SET NULL")
    )
    linha: Mapped[int | None] = mapped_column(Integer)
    registro: Mapped[str | None] = mapped_column(String(4))
