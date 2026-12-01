"""Linha de comando administrativa.

    python -m app.cli criar-organizacao --nome "Escritório" --admin-email a@b.com.br --admin-nome "Admin"

A senha é pedida no terminal (ou lida de ADMIN_PASSWORD) — nunca passada como argumento.
"""

import argparse
import getpass
import os
import sys

from sqlalchemy import select

from app.core.security import SENHA_MINIMA, gerar_hash_senha
from app.db.session import SessionLocal
from app.domain.enums import PapelUsuario
from app.models import Organizacao, Usuario
from app.services import auditoria


def criar_organizacao(nome: str, email: str, admin_nome: str, senha: str) -> None:
    with SessionLocal() as db:
        if db.scalar(select(Usuario).where(Usuario.email == email.lower())):
            sys.exit(f"Já existe usuário com o e-mail {email}")
        org = Organizacao(nome=nome)
        db.add(org)
        db.flush()
        usuario = Usuario(
            organizacao_id=org.id,
            nome=admin_nome,
            email=email.lower(),
            senha_hash=gerar_hash_senha(senha),
            papel=PapelUsuario.ADMIN.value,
        )
        db.add(usuario)
        db.flush()
        auditoria.registrar(
            db,
            "organizacao.criada",
            organizacao_id=org.id,
            usuario_id=usuario.id,
            entidade="organizacoes",
            entidade_id=org.id,
            resumo="via CLI",
        )
        db.commit()
        print(f"Organização criada: {org.id}\nAdministrador: {usuario.email}")


def main(argv: list[str] | None = None) -> None:
    p = argparse.ArgumentParser(prog="app.cli")
    sub = p.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("criar-organizacao")
    c.add_argument("--nome", required=True)
    c.add_argument("--admin-email", required=True)
    c.add_argument("--admin-nome", required=True)
    a = p.parse_args(argv)
    if a.cmd == "criar-organizacao":
        senha = os.environ.get("ADMIN_PASSWORD") or getpass.getpass(f"Senha (mín. {SENHA_MINIMA}): ")
        criar_organizacao(a.nome, a.admin_email, a.admin_nome, senha)


if __name__ == "__main__":
    main()
