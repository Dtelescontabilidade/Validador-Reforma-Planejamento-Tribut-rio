import uuid

from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.api.deps import exigir_papel, usuario_atual
from app.db.session import get_db
from app.domain.enums import Confianca, PapelUsuario
from app.models import Empresa, Estabelecimento, Usuario
from app.schemas.comum import EmpresaIn, EmpresaOut, EstabelecimentoIn, EstabelecimentoOut
from app.services import auditoria

router = APIRouter(prefix="/empresas", tags=["empresas"])


def _empresa_da_org(db: Session, empresa_id: uuid.UUID, usuario: Usuario) -> Empresa:
    empresa = db.scalar(
        select(Empresa)
        .options(selectinload(Empresa.estabelecimentos))
        .where(Empresa.id == empresa_id, Empresa.organizacao_id == usuario.organizacao_id)
    )
    if empresa is None:  # mesma resposta para inexistente e de outra organização
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Empresa não encontrada")
    return empresa


def _novo_estabelecimento(dados: EstabelecimentoIn) -> Estabelecimento:
    return Estabelecimento(
        **dados.model_dump(),
        matriz=dados.cnpj[8:12] == "0001",
        fonte_cadastral="manual",
        confianca=Confianca.NAO_CONFIRMADO.value,  # cadastro manual não é fonte oficial (Regra 8)
    )


@router.get("", response_model=list[EmpresaOut])
def listar(usuario: Usuario = Depends(usuario_atual), db: Session = Depends(get_db)):
    return db.scalars(
        select(Empresa)
        .options(selectinload(Empresa.estabelecimentos))
        .where(Empresa.organizacao_id == usuario.organizacao_id)
        .order_by(Empresa.razao_social)
    ).all()


@router.post("", response_model=EmpresaOut, status_code=status.HTTP_201_CREATED)
def criar(
    dados: EmpresaIn,
    request: Request,
    usuario: Usuario = Depends(exigir_papel(PapelUsuario.ANALISTA)),
    db: Session = Depends(get_db),
):
    raiz = dados.estabelecimento.cnpj[:8]
    if db.scalar(select(Empresa.id).where(Empresa.organizacao_id == usuario.organizacao_id, Empresa.cnpj_raiz == raiz)):
        raise HTTPException(status.HTTP_409_CONFLICT, "Empresa com esta raiz de CNPJ já cadastrada")
    empresa = Empresa(
        organizacao_id=usuario.organizacao_id,
        cnpj_raiz=raiz,
        **dados.model_dump(exclude={"estabelecimento"}),
    )
    empresa.estabelecimentos.append(_novo_estabelecimento(dados.estabelecimento))
    db.add(empresa)
    db.flush()
    auditoria.registrar(
        db,
        "empresa.criada",
        organizacao_id=usuario.organizacao_id,
        usuario_id=usuario.id,
        entidade="empresas",
        entidade_id=empresa.id,
        detalhes={"cnpj_raiz": raiz},
        ip=request.client.host if request.client else None,
    )
    db.commit()
    return _empresa_da_org(db, empresa.id, usuario)


@router.get("/{empresa_id}", response_model=EmpresaOut)
def obter(empresa_id: uuid.UUID, usuario: Usuario = Depends(usuario_atual), db: Session = Depends(get_db)):
    return _empresa_da_org(db, empresa_id, usuario)


@router.post("/{empresa_id}/estabelecimentos", response_model=EstabelecimentoOut, status_code=status.HTTP_201_CREATED)
def adicionar_estabelecimento(
    empresa_id: uuid.UUID,
    dados: EstabelecimentoIn,
    usuario: Usuario = Depends(exigir_papel(PapelUsuario.ANALISTA)),
    db: Session = Depends(get_db),
):
    empresa = _empresa_da_org(db, empresa_id, usuario)
    if dados.cnpj[:8] != empresa.cnpj_raiz:
        raise HTTPException(422, "CNPJ não pertence à raiz da empresa")
    if any(e.cnpj == dados.cnpj for e in empresa.estabelecimentos):
        raise HTTPException(status.HTTP_409_CONFLICT, "Estabelecimento já cadastrado")
    est = _novo_estabelecimento(dados)
    empresa.estabelecimentos.append(est)
    db.flush()
    auditoria.registrar(
        db,
        "estabelecimento.criado",
        organizacao_id=usuario.organizacao_id,
        usuario_id=usuario.id,
        entidade="estabelecimentos",
        entidade_id=est.id,
        detalhes={"cnpj": dados.cnpj},
    )
    db.commit()
    return est
