"""Dependências: usuário autenticado e verificação de papel."""

import uuid
from collections.abc import Callable

import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.security import decodificar_token
from app.db.session import get_db
from app.domain.enums import PapelUsuario
from app.models import Usuario

oauth2 = OAuth2PasswordBearer(tokenUrl=f"{get_settings().api_prefix}/auth/login")

_HIERARQUIA = [PapelUsuario.LEITOR, PapelUsuario.ANALISTA, PapelUsuario.GESTOR, PapelUsuario.ADMIN]


def usuario_atual(token: str = Depends(oauth2), db: Session = Depends(get_db)) -> Usuario:
    erro = HTTPException(status.HTTP_401_UNAUTHORIZED, "Credenciais inválidas", headers={"WWW-Authenticate": "Bearer"})
    try:
        payload = decodificar_token(token)
        usuario_id = uuid.UUID(payload["sub"])
    except (jwt.PyJWTError, KeyError, ValueError) as e:
        raise erro from e
    usuario = db.get(Usuario, usuario_id)
    if usuario is None or not usuario.ativo or str(usuario.organizacao_id) != payload.get("org"):
        raise erro
    return usuario


def exigir_papel(minimo: PapelUsuario) -> Callable[[Usuario], Usuario]:
    def _verificar(usuario: Usuario = Depends(usuario_atual)) -> Usuario:
        if _HIERARQUIA.index(PapelUsuario(usuario.papel)) < _HIERARQUIA.index(minimo):
            raise HTTPException(status.HTTP_403_FORBIDDEN, "Permissão insuficiente")
        return usuario

    return _verificar
