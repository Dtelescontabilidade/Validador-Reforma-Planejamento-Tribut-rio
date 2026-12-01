"""Base legislativa versionada (Fase 6; base mínima antecipada na Fase 5)."""

import uuid
from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import Date, DateTime, ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base, Quantidade, Timestamps, UUIDPk
from app.domain.enums import NaturezaParametro, StatusRevisao


class Norma(UUIDPk, Timestamps, Base):
    __tablename__ = "normas"
    __table_args__ = (UniqueConstraint("tipo", "numero", "ano", "orgao"),)
    tipo: Mapped[str] = mapped_column(String(60))  # lei_complementar, decreto, instrucao_normativa...
    numero: Mapped[str] = mapped_column(String(20))
    ano: Mapped[int] = mapped_column(Integer)
    orgao: Mapped[str] = mapped_column(String(60))
    ementa: Mapped[str | None] = mapped_column(Text)
    data_publicacao: Mapped[date | None] = mapped_column(Date)
    url_oficial: Mapped[str | None] = mapped_column(String(500))
    revogada_em: Mapped[date | None] = mapped_column(Date)
    revogada_por_id: Mapped[uuid.UUID | None] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("normas.id", ondelete="SET NULL")
    )


class Dispositivo(UUIDPk, Timestamps, Base):
    __tablename__ = "dispositivos"
    __table_args__ = (UniqueConstraint("norma_id", "rotulo"),)
    norma_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("normas.id", ondelete="CASCADE"), index=True
    )
    pai_id: Mapped[uuid.UUID | None] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("dispositivos.id", ondelete="CASCADE")
    )
    rotulo: Mapped[str] = mapped_column(String(120))  # ex.: "art. 381, § 1º, I"
    nivel: Mapped[str] = mapped_column(String(20))  # artigo, paragrafo, inciso, alinea, item
    tributos: Mapped[list] = mapped_column(JSONB, default=list)


class VersaoDispositivo(UUIDPk, Base):
    __tablename__ = "versoes_dispositivo"
    dispositivo_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("dispositivos.id", ondelete="CASCADE"), index=True
    )
    texto: Mapped[str] = mapped_column(Text)
    hash_texto: Mapped[str] = mapped_column(String(64))
    vigencia_inicio: Mapped[date] = mapped_column(Date)
    vigencia_fim: Mapped[date | None] = mapped_column(Date)
    norma_alteradora_id: Mapped[uuid.UUID | None] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("normas.id", ondelete="SET NULL")
    )
    url_fonte: Mapped[str | None] = mapped_column(String(500))
    capturado_em: Mapped[datetime] = mapped_column(DateTime(timezone=True))


class RegraTributaria(UUIDPk, Timestamps, Base):
    __tablename__ = "regras_tributarias"
    __table_args__ = (UniqueConstraint("codigo", "versao"),)
    codigo: Mapped[str] = mapped_column(String(40))  # ex.: EST-01
    versao: Mapped[str] = mapped_column(String(20))
    descricao: Mapped[str] = mapped_column(Text)
    tributos: Mapped[list] = mapped_column(JSONB, default=list)
    fundamentos: Mapped[list] = mapped_column(JSONB, default=list)  # [dispositivo_id]
    condicoes: Mapped[dict] = mapped_column(JSONB, default=dict)
    vigencia_inicio: Mapped[date] = mapped_column(Date)
    vigencia_fim: Mapped[date | None] = mapped_column(Date)
    status_revisao: Mapped[str] = mapped_column(String(40), default=StatusRevisao.RASCUNHO.value)
    validado_por: Mapped[str | None] = mapped_column(String(200))
    validado_em: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))


class ParametroTributario(UUIDPk, Timestamps, Base):
    __tablename__ = "parametros_tributarios"
    codigo: Mapped[str] = mapped_column(String(60), index=True)  # ex.: CBS_EST_PERC_NACIONAL
    descricao: Mapped[str] = mapped_column(String(300))
    valor: Mapped[Decimal] = mapped_column(Quantidade)
    unidade: Mapped[str] = mapped_column(String(20))  # percentual, meses, reais
    natureza: Mapped[str] = mapped_column(String(40), default=NaturezaParametro.LEGAL.value)
    vigencia_inicio: Mapped[date] = mapped_column(Date)
    vigencia_fim: Mapped[date | None] = mapped_column(Date)
    dispositivo_id: Mapped[uuid.UUID | None] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("dispositivos.id", ondelete="SET NULL")
    )
    fonte: Mapped[str | None] = mapped_column(String(500))
