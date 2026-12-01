"""Armazenamento imutável dos originais: nome físico = SHA-256, permissão somente-leitura."""

import hashlib
import os
import shutil
import tempfile
import uuid
from pathlib import Path
from typing import BinaryIO

from app.core.config import get_settings

_BLOCO = 1024 * 1024


class ArquivoGrandeDemais(Exception):
    pass


def raiz() -> Path:
    r = get_settings().storage_dir.resolve()
    r.mkdir(parents=True, exist_ok=True)
    return r


def receber_temporario(origem: BinaryIO) -> tuple[Path, str, int]:
    """Copia o upload em blocos para um temporário, calculando SHA-256 e respeitando o limite."""
    limite = get_settings().max_upload_bytes
    h = hashlib.sha256()
    tamanho = 0
    pasta_tmp = raiz() / "_tmp"
    pasta_tmp.mkdir(exist_ok=True)
    fd, nome = tempfile.mkstemp(dir=pasta_tmp)
    try:
        with os.fdopen(fd, "wb") as destino:
            while bloco := origem.read(_BLOCO):
                tamanho += len(bloco)
                if tamanho > limite:
                    raise ArquivoGrandeDemais(f"Arquivo excede {get_settings().max_upload_mb} MB")
                h.update(bloco)
                destino.write(bloco)
    except BaseException:
        Path(nome).unlink(missing_ok=True)
        raise
    return Path(nome), h.hexdigest(), tamanho


def guardar_definitivo(temporario: Path, organizacao_id: uuid.UUID, sha256: str) -> str:
    """Move para <raiz>/<organizacao>/<sha[:2]>/<sha>, 0440. Retorna caminho relativo à raiz."""
    if not all(c in "0123456789abcdef" for c in sha256) or len(sha256) != 64:
        raise ValueError("SHA-256 inválido")
    relativo = Path(str(organizacao_id)) / sha256[:2] / sha256
    destino = (raiz() / relativo).resolve()
    if raiz() not in destino.parents:
        raise ValueError("Caminho fora do armazenamento")
    destino.parent.mkdir(parents=True, exist_ok=True)
    if destino.exists():
        temporario.unlink(missing_ok=True)
    else:
        shutil.move(str(temporario), destino)
        os.chmod(destino, 0o440)
    return str(relativo)


def caminho_absoluto(relativo: str) -> Path:
    destino = (raiz() / relativo).resolve()
    if raiz() not in destino.parents:
        raise ValueError("Caminho fora do armazenamento")
    return destino
