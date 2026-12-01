"""Painel principal. Métricas de fases ainda não implementadas retornam nulo — nunca zero ou valor fictício."""

from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.api.deps import usuario_atual
from app.db.session import get_db
from app.domain.enums import StatusArquivo
from app.models import ArquivoImportado, Empresa, Usuario
from app.schemas.comum import Metrica, PainelOut

router = APIRouter(prefix="/painel", tags=["painel"])


def _futura(fase: int) -> Metrica:
    return Metrica(valor=None, disponivel_a_partir_da_fase=fase)


@router.get("/resumo", response_model=PainelOut)
def resumo(usuario: Usuario = Depends(usuario_atual), db: Session = Depends(get_db)):
    org = usuario.organizacao_id
    empresas = db.scalar(select(func.count()).select_from(Empresa).where(Empresa.organizacao_id == org)) or 0
    por_tipo = dict(
        db.execute(
            select(ArquivoImportado.tipo, func.count())
            .where(ArquivoImportado.organizacao_id == org)
            .group_by(ArquivoImportado.tipo)
        ).all()
    )
    por_status = dict(
        db.execute(
            select(ArquivoImportado.status, func.count())
            .where(ArquivoImportado.organizacao_id == org)
            .group_by(ArquivoImportado.status)
        ).all()
    )
    total = sum(por_tipo.values())
    processados = sum(
        n
        for s, n in por_status.items()
        if s in {StatusArquivo.IDENTIFICADO, StatusArquivo.COM_PENDENCIAS, StatusArquivo.PROCESSADO}
    )
    return PainelOut(
        empresas_cadastradas=Metrica(valor=empresas),
        arquivos_importados=Metrica(valor=total),
        arquivos_com_pendencias=Metrica(valor=por_status.get(StatusArquivo.COM_PENDENCIAS.value, 0)),
        processamentos_realizados=Metrica(valor=processados),
        diagnosticos_concluidos=_futura(4),
        analises_pendentes=_futura(4),
        oportunidades_tributarias=_futura(4),
        creditos_potenciais=_futura(5),
        economia_estimada=_futura(8),
        alertas_legislativos=_futura(6),
        planejamentos_em_andamento=_futura(8),
        arquivos_por_tipo=por_tipo,
    )
