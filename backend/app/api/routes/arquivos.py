import uuid

from fastapi import APIRouter, Depends, File, Form, HTTPException, Request, UploadFile, status
from fastapi.responses import JSONResponse
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import exigir_papel, usuario_atual
from app.db.session import get_db
from app.domain.enums import PapelUsuario
from app.models import ArquivoImportado, Usuario
from app.schemas.comum import ArquivoOut
from app.services.importacao import ContextoUsuario, ErroImportacao, importar

router = APIRouter(prefix="/arquivos", tags=["arquivos"])


@router.post("", response_model=ArquivoOut, status_code=status.HTTP_201_CREATED)
def enviar(
    request: Request,
    arquivo: UploadFile = File(...),
    empresa_id: uuid.UUID | None = Form(default=None),
    usuario: Usuario = Depends(exigir_papel(PapelUsuario.ANALISTA)),
    db: Session = Depends(get_db),
):
    ctx = ContextoUsuario(usuario.id, usuario.organizacao_id, request.client.host if request.client else None)
    try:
        return importar(db, ctx, arquivo.filename or "sem_nome", arquivo.file, empresa_id)
    except ErroImportacao as e:
        db.rollback()
        return JSONResponse(status_code=e.status_code, content={"detail": e.mensagem, **e.extra})


@router.get("", response_model=list[ArquivoOut])
def listar(
    empresa_id: uuid.UUID | None = None,
    usuario: Usuario = Depends(usuario_atual),
    db: Session = Depends(get_db),
):
    q = select(ArquivoImportado).where(ArquivoImportado.organizacao_id == usuario.organizacao_id)
    if empresa_id:
        q = q.where(ArquivoImportado.empresa_id == empresa_id)
    return db.scalars(q.order_by(ArquivoImportado.criado_em.desc()).limit(500)).all()


@router.get("/{arquivo_id}", response_model=ArquivoOut)
def obter(arquivo_id: uuid.UUID, usuario: Usuario = Depends(usuario_atual), db: Session = Depends(get_db)):
    arq = db.scalar(
        select(ArquivoImportado).where(
            ArquivoImportado.id == arquivo_id, ArquivoImportado.organizacao_id == usuario.organizacao_id
        )
    )
    if arq is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Arquivo não encontrado")
    return arq
