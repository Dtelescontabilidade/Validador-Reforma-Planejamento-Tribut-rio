"""Multi-inquilino e cadastro de empresas."""

import uuid
from datetime import date

from sqlalchemy import Boolean, Date, ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, Timestamps, UUIDPk
from app.domain.enums import Confianca, PapelUsuario, RegimePisCofins, RegimeTributario


class Organizacao(UUIDPk, Timestamps, Base):
    """Inquilino: escritório contábil ou empresa usuária. Raiz do isolamento de dados."""

    __tablename__ = "organizacoes"
    nome: Mapped[str] = mapped_column(String(200))
    documento: Mapped[str | None] = mapped_column(String(14))
    ativa: Mapped[bool] = mapped_column(Boolean, default=True)


class Usuario(UUIDPk, Timestamps, Base):
    __tablename__ = "usuarios"
    organizacao_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("organizacoes.id", ondelete="CASCADE"), index=True
    )
    nome: Mapped[str] = mapped_column(String(200))
    email: Mapped[str] = mapped_column(String(254), unique=True)
    senha_hash: Mapped[str] = mapped_column(String(255))
    papel: Mapped[str] = mapped_column(String(40), default=PapelUsuario.ANALISTA.value)
    ativo: Mapped[bool] = mapped_column(Boolean, default=True)


class Empresa(UUIDPk, Timestamps, Base):
    """Empresa analisada, identificada pela raiz do CNPJ (8 posições, alfanumérica)."""

    __tablename__ = "empresas"
    __table_args__ = (UniqueConstraint("organizacao_id", "cnpj_raiz"),)
    organizacao_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("organizacoes.id", ondelete="CASCADE"), index=True
    )
    cnpj_raiz: Mapped[str] = mapped_column(String(8))
    razao_social: Mapped[str] = mapped_column(String(300))
    nome_fantasia: Mapped[str | None] = mapped_column(String(300))
    natureza_juridica: Mapped[str | None] = mapped_column(String(10))
    data_abertura: Mapped[date | None] = mapped_column(Date)
    observacoes: Mapped[str | None] = mapped_column(Text)

    estabelecimentos: Mapped[list["Estabelecimento"]] = relationship(
        back_populates="empresa", cascade="all, delete-orphan", order_by="Estabelecimento.cnpj"
    )


class Estabelecimento(UUIDPk, Timestamps, Base):
    __tablename__ = "estabelecimentos"
    __table_args__ = (UniqueConstraint("empresa_id", "cnpj"),)
    empresa_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("empresas.id", ondelete="CASCADE"), index=True
    )
    cnpj: Mapped[str] = mapped_column(String(14))
    matriz: Mapped[bool] = mapped_column(Boolean, default=False)
    cnae_principal: Mapped[str | None] = mapped_column(String(7))
    cnaes_secundarios: Mapped[list] = mapped_column(JSONB, default=list)
    logradouro: Mapped[str | None] = mapped_column(String(300))
    municipio: Mapped[str | None] = mapped_column(String(120))
    codigo_municipio_ibge: Mapped[str | None] = mapped_column(String(7))
    uf: Mapped[str | None] = mapped_column(String(2))
    cep: Mapped[str | None] = mapped_column(String(8))
    inscricao_estadual: Mapped[str | None] = mapped_column(String(20))
    inscricao_municipal: Mapped[str | None] = mapped_column(String(20))
    situacao_cadastral: Mapped[str | None] = mapped_column(String(40))
    data_situacao_cadastral: Mapped[date | None] = mapped_column(Date)
    fonte_cadastral: Mapped[str] = mapped_column(String(40), default="manual")
    consulta_externa_id: Mapped[uuid.UUID | None] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("consultas_externas.id", ondelete="SET NULL")
    )
    confianca: Mapped[str] = mapped_column(String(40), default=Confianca.NAO_CONFIRMADO.value)

    empresa: Mapped[Empresa] = relationship(back_populates="estabelecimentos")


class EnquadramentoTributario(UUIDPk, Timestamps, Base):
    """Regime por ano-calendário. Seção 8: nunca concluir só pelo 0110 — evidências e divergências."""

    __tablename__ = "enquadramentos_tributarios"
    __table_args__ = (UniqueConstraint("empresa_id", "ano_calendario"),)
    empresa_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("empresas.id", ondelete="CASCADE"), index=True
    )
    ano_calendario: Mapped[int] = mapped_column(Integer)
    regime_irpj: Mapped[str] = mapped_column(String(40), default=RegimeTributario.NAO_IDENTIFICADO.value)
    regime_pis_cofins: Mapped[str] = mapped_column(String(40), default=RegimePisCofins.NAO_IDENTIFICADO.value)
    opcao_regime_regular_ibs_cbs: Mapped[bool | None] = mapped_column(Boolean)
    evidencias: Mapped[list] = mapped_column(JSONB, default=list)
    divergencias: Mapped[list] = mapped_column(JSONB, default=list)
    confianca: Mapped[str] = mapped_column(String(40), default=Confianca.PENDENTE_VALIDACAO.value)
    status_revisao: Mapped[str] = mapped_column(String(40), default="rascunho")
