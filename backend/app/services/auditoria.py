"""Trilha de auditoria (somente inserção)."""

import uuid

from sqlalchemy.orm import Session

from app.models import LogAuditoria


def registrar(
    db: Session,
    acao: str,
    *,
    organizacao_id: uuid.UUID | None = None,
    usuario_id: uuid.UUID | None = None,
    entidade: str | None = None,
    entidade_id: uuid.UUID | str | None = None,
    detalhes: dict | None = None,
    ip: str | None = None,
    resumo: str | None = None,
) -> LogAuditoria:
    log = LogAuditoria(
        acao=acao,
        organizacao_id=organizacao_id,
        usuario_id=usuario_id,
        entidade=entidade,
        entidade_id=str(entidade_id) if entidade_id else None,
        detalhes=detalhes or {},
        ip=ip,
        resumo=resumo,
    )
    db.add(log)
    return log
