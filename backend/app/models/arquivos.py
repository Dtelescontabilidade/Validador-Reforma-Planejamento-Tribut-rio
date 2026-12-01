"""Arquivos importados (originais imutáveis), escriturações e consultas externas."""

import uuid
from datetime import date, datetime

from sqlalchemy import BigInteger, Date, DateTime, ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base, Timestamps, UUIDPk
from app.domain.enums import StatusArquivo, TipoArquivo


class ArquivoImportado(UUIDPk, Timestamps, Base):
    __tablename__ = "arquivos_importados"
    __table_args__ = (UniqueConstraint("organizacao_id", "sha256"),)
    organizacao_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("organizacoes.id", ondelete="CASCADE"), index=True
    )
    empresa_id: Mapped[uuid.UUID | None] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("empresas.id", ondelete="SET NULL"), index=True
    )
    enviado_por_id: Mapped[uuid.UUID | None] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("usuarios.id", ondelete="SET NULL")
    )
    nome_original: Mapped[str] = mapped_column(String(500))
    caminho_armazenamento: Mapped[str] = mapped_column(String(500))
    sha256: Mapped[str] = mapped_column(String(64))
    tamanho_bytes: Mapped[int] = mapped_column(BigInteger)
    codificacao: Mapped[str | None] = mapped_column(String(20))
    tipo: Mapped[str] = mapped_column(String(40), default=TipoArquivo.DESCONHECIDO.value, index=True)
    status: Mapped[str] = mapped_column(String(40), default=StatusArquivo.RECEBIDO.value)
    cnpj: Mapped[str | None] = mapped_column(String(14), index=True)
    nome_empresarial: Mapped[str | None] = mapped_column(String(300))
    uf: Mapped[str | None] = mapped_column(String(2))
    data_inicial: Mapped[date | None] = mapped_column(Date)
    data_final: Mapped[date | None] = mapped_column(Date)
    versao_leiaute: Mapped[str | None] = mapped_column(String(10))
    finalidade: Mapped[str | None] = mapped_column(String(60))
    total_linhas: Mapped[int | None] = mapped_column(Integer)
    contagem_registros: Mapped[dict] = mapped_column(JSONB, default=dict)
    cabecalho: Mapped[dict] = mapped_column(JSONB, default=dict)
    pendencias: Mapped[list] = mapped_column(JSONB, default=list)


class Escrituracao(UUIDPk, Timestamps, Base):
    """Escrituração consolidada: aponta o arquivo vigente (original × retificadora) e o histórico."""

    __tablename__ = "escrituracoes"
    __table_args__ = (UniqueConstraint("empresa_id", "tipo", "cnpj", "data_inicial", "data_final"),)
    empresa_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("empresas.id", ondelete="CASCADE"), index=True
    )
    tipo: Mapped[str] = mapped_column(String(40))
    cnpj: Mapped[str] = mapped_column(String(14))
    data_inicial: Mapped[date] = mapped_column(Date)
    data_final: Mapped[date] = mapped_column(Date)
    arquivo_vigente_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("arquivos_importados.id", ondelete="RESTRICT")
    )
    historico_arquivos: Mapped[list] = mapped_column(JSONB, default=list)
    status_processamento: Mapped[str] = mapped_column(String(40), default="identificada")


class ConsultaExterna(UUIDPk, Base):
    """Log de toda consulta a fonte externa, com resposta bruta (prova de que foi realizada — Regra 1)."""

    __tablename__ = "consultas_externas"
    organizacao_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("organizacoes.id", ondelete="CASCADE"), index=True
    )
    fonte: Mapped[str] = mapped_column(String(60))
    tipo_consulta: Mapped[str] = mapped_column(String(60))
    chave: Mapped[str] = mapped_column(String(60), index=True)
    realizada_em: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    status_http: Mapped[int | None] = mapped_column(Integer)
    sucesso: Mapped[bool] = mapped_column(default=False)
    resposta_bruta: Mapped[dict | None] = mapped_column(JSONB)
    erro: Mapped[str | None] = mapped_column(Text)
    data_referencia_dados: Mapped[date | None] = mapped_column(Date)
