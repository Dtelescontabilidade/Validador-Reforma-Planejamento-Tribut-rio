from fastapi import APIRouter, Depends, HTTPException, Request, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.api.deps import usuario_atual
from app.core.security import criar_token, verificar_senha
from app.db.session import get_db
from app.models import Usuario
from app.schemas.comum import Token, UsuarioOut
from app.services import auditoria

router = APIRouter(prefix="/auth", tags=["autenticação"])


@router.post("/login", response_model=Token)
def login(request: Request, form: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    email = form.username.strip().lower()
    usuario = db.scalar(select(Usuario).where(func.lower(Usuario.email) == email))
    ip = request.client.host if request.client else None
    if usuario is None or not usuario.ativo or not verificar_senha(form.password, usuario.senha_hash):
        auditoria.registrar(
            db,
            "auth.login_falhou",
            organizacao_id=usuario.organizacao_id if usuario else None,
            usuario_id=usuario.id if usuario else None,
            detalhes={"email": email},
            ip=ip,
        )
        db.commit()
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "E-mail ou senha inválidos")
    auditoria.registrar(db, "auth.login", organizacao_id=usuario.organizacao_id, usuario_id=usuario.id, ip=ip)
    db.commit()
    return Token(access_token=criar_token(usuario.id, usuario.organizacao_id, usuario.papel))


@router.get("/me", response_model=UsuarioOut)
def me(usuario: Usuario = Depends(usuario_atual)):
    return usuario
