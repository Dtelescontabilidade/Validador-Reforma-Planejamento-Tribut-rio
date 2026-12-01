"""Diagnósticos, achados, simulações, planos de ação, relatórios e auditoria."""

import uuid
from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import Date, DateTime, ForeignKey, String, Text, func
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base, Monetario, Timestamps, UUIDPk
from app.domain.enums import Confianca, Prioridade, StatusAcao, StatusRevisao


def _fk_empresa() -> Mapped[uuid.UUID]:
    return mapped_column(PG_UUID(as_uuid=True), ForeignKey("empresas.id", ondelete="CASCADE"), index=True)


class Diagnostico(UUIDPk, Timestamps, Base):
    __tablename__ = "diagnosticos"
    empresa_id: Mapped[uuid.UUID] = _fk_empresa()
    tipo: Mapped[str] = mapped_column(String(60))
    data_inicial: Mapped[date | None] = mapped_column(Date)
    data_final: Mapped[date | None] = mapped_column(Date)
    versao_motor: Mapped[str] = mapped_column(String(20))
    versao_regras: Mapped[str | None] = mapped_column(String(40))
    arquivos_utilizados: Mapped[list] = mapped_column(JSONB, default=list)
    premissas: Mapped[list] = mapped_column(JSONB, default=list)
    resumo: Mapped[dict] = mapped_column(JSONB, default=dict)
    status_revisao: Mapped[str] = mapped_column(String(40), default=StatusRevisao.RASCUNHO.value)
    concluido_em: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))


class Achado(UUIDPk, Timestamps, Base):
    __tablename__ = "achados"
    diagnostico_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("diagnosticos.id", ondelete="CASCADE"), index=True
    )
    categoria: Mapped[str] = mapped_column(String(60))  # oportunidade, risco, inconsistencia
    codigo: Mapped[str] = mapped_column(String(60))
    titulo: Mapped[str] = mapped_column(String(300))
    descricao: Mapped[str] = mapped_column(Text)
    valor_envolvido: Mapped[Decimal | None] = mapped_column(Monetario)
    evidencias: Mapped[list] = mapped_column(JSONB, default=list)  # [{arquivo_id, linha, registro}]
    fundamentos: Mapped[list] = mapped_column(JSONB, default=list)
    recomendacao: Mapped[str | None] = mapped_column(Text)
    confianca: Mapped[str] = mapped_column(String(40), default=Confianca.PENDENTE_VALIDACAO.value)
    status_revisao: Mapped[str] = mapped_column(String(40), default=StatusRevisao.RASCUNHO.value)


class Simulacao(UUIDPk, Timestamps, Base):
    __tablename__ = "simulacoes"
    empresa_id: Mapped[uuid.UUID] = _fk_empresa()
    tipo: Mapped[str] = mapped_column(String(60))  # regimes, reforma, precos, fornecedores, cenarios
    nome: Mapped[str] = mapped_column(String(200))
    entradas: Mapped[dict] = mapped_column(JSONB, default=dict)  # cada entrada marcada com NaturezaDado
    parametros: Mapped[list] = mapped_column(JSONB, default=list)  # [parametro_id]
    resultados: Mapped[dict] = mapped_column(JSONB, default=dict)
    memoria_calculo: Mapped[dict] = mapped_column(JSONB, default=dict)
    versao_motor: Mapped[str] = mapped_column(String(20))
    confianca: Mapped[str] = mapped_column(String(40), default=Confianca.ESTIMADO.value)
    status_revisao: Mapped[str] = mapped_column(String(40), default=StatusRevisao.RASCUNHO.value)


class PlanoAcao(UUIDPk, Timestamps, Base):
    __tablename__ = "planos_acao"
    empresa_id: Mapped[uuid.UUID] = _fk_empresa()
    diagnostico_id: Mapped[uuid.UUID | None] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("diagnosticos.id", ondelete="SET NULL")
    )
    titulo: Mapped[str] = mapped_column(String(200))
    status_revisao: Mapped[str] = mapped_column(String(40), default=StatusRevisao.RASCUNHO.value)


class AcaoPlano(UUIDPk, Timestamps, Base):
    """Seção 16: toda ação nasce de um achado (sem recomendações genéricas)."""

    __tablename__ = "acoes_plano"
    plano_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("planos_acao.id", ondelete="CASCADE"), index=True
    )
    achado_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("achados.id", ondelete="CASCADE"), index=True
    )
    etapa: Mapped[str] = mapped_column(String(60))
    acao: Mapped[str] = mapped_column(Text)
    justificativa: Mapped[str] = mapped_column(Text)
    fundamentos: Mapped[list] = mapped_column(JSONB, default=list)
    prioridade: Mapped[str] = mapped_column(String(40), default=Prioridade.MEDIA.value)
    responsavel_sugerido: Mapped[str | None] = mapped_column(String(200))
    prazo: Mapped[date | None] = mapped_column(Date)
    impacto_financeiro: Mapped[Decimal | None] = mapped_column(Monetario)
    risco: Mapped[str | None] = mapped_column(Text)
    status: Mapped[str] = mapped_column(String(40), default=StatusAcao.NAO_INICIADA.value)
    evidencias_necessarias: Mapped[list] = mapped_column(JSONB, default=list)


class Relatorio(UUIDPk, Timestamps, Base):
    __tablename__ = "relatorios"
    empresa_id: Mapped[uuid.UUID] = _fk_empresa()
    tipo: Mapped[str] = mapped_column(String(60))
    formato: Mapped[str] = mapped_column(String(10))
    caminho_armazenamento: Mapped[str] = mapped_column(String(500))
    origem: Mapped[dict] = mapped_column(JSONB, default=dict)  # diagnostico/simulacao/analise usados
    gerado_por_id: Mapped[uuid.UUID | None] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("usuarios.id", ondelete="SET NULL")
    )


class LogAuditoria(UUIDPk, Base):
    """Somente inserção. Na Fase 10 o papel do banco da aplicação perde UPDATE/DELETE nesta tabela."""

    __tablename__ = "log_auditoria"
    ocorrido_em: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), index=True)
    organizacao_id: Mapped[uuid.UUID | None] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("organizacoes.id", ondelete="SET NULL"), index=True
    )
    usuario_id: Mapped[uuid.UUID | None] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("usuarios.id", ondelete="SET NULL")
    )
    acao: Mapped[str] = mapped_column(String(60))
    entidade: Mapped[str | None] = mapped_column(String(60))
    entidade_id: Mapped[str | None] = mapped_column(String(64))
    detalhes: Mapped[dict] = mapped_column(JSONB, default=dict)
    ip: Mapped[str | None] = mapped_column(String(45))
    resumo: Mapped[str | None] = mapped_column(Text)
