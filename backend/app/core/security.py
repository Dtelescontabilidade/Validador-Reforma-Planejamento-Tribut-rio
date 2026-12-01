"""Hash de senha (Argon2id) e tokens JWT."""

from datetime import UTC, datetime, timedelta
from uuid import UUID

import jwt
from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerifyMismatchError

from app.core.config import get_settings

_hasher = PasswordHasher()  # Argon2id com parâmetros recomendados (RFC 9106)
ALGORITMO = "HS256"
SENHA_MINIMA = 10


def gerar_hash_senha(senha: str) -> str:
    if len(senha) < SENHA_MINIMA:
        raise ValueError(f"A senha deve ter ao menos {SENHA_MINIMA} caracteres")
    return _hasher.hash(senha)


def verificar_senha(senha: str, hash_armazenado: str) -> bool:
    try:
        return _hasher.verify(hash_armazenado, senha)
    except (VerifyMismatchError, InvalidHashError):
        return False


def criar_token(usuario_id: UUID, organizacao_id: UUID, papel: str) -> str:
    s = get_settings()
    agora = datetime.now(UTC)
    payload = {
        "sub": str(usuario_id),
        "org": str(organizacao_id),
        "papel": papel,
        "iat": agora,
        "exp": agora + timedelta(minutes=s.access_token_expire_minutes),
    }
    return jwt.encode(payload, s.secret_key, algorithm=ALGORITMO)


def decodificar_token(token: str) -> dict:
    return jwt.decode(token, get_settings().secret_key, algorithms=[ALGORITMO])
