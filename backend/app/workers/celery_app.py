"""Worker Celery. Processamento pesado (interpretação completa, motores, relatórios) roda aqui a partir da Fase 3."""

import uuid

from celery import Celery

from app.core.config import get_settings

celery_app = Celery("tributario", broker=get_settings().redis_url, backend=get_settings().redis_url)
celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    task_acks_late=True,
    worker_prefetch_multiplier=1,
    timezone="America/Sao_Paulo",
)


@celery_app.task(name="arquivos.reidentificar")
def reidentificar(arquivo_id: str) -> dict:
    """Reexecuta a identificação de um arquivo já armazenado (útil após atualização do detector)."""
    from app.db.session import SessionLocal
    from app.domain import sped
    from app.models import ArquivoImportado
    from app.services import armazenamento

    with SessionLocal() as db:
        arq = db.get(ArquivoImportado, uuid.UUID(arquivo_id))
        if arq is None:
            return {"ok": False, "erro": "arquivo não encontrado"}
        r = sped.identificar(armazenamento.caminho_absoluto(arq.caminho_armazenamento))
        arq.tipo, arq.cnpj, arq.versao_leiaute = r.tipo, r.cnpj, r.versao_leiaute
        arq.data_inicial, arq.data_final, arq.finalidade = r.data_inicial, r.data_final, r.finalidade
        arq.contagem_registros, arq.pendencias = r.contagem_registros, r.pendencias_dict()
        db.commit()
        return {"ok": True, "tipo": r.tipo, "pendencias": len(r.pendencias)}
