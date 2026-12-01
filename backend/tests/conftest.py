"""Fixtures. Os testes rodam contra PostgreSQL real, num banco dedicado (TEST_DATABASE_URL)."""

import os
import tempfile

# Configuração precisa existir antes de importar a aplicação
os.environ["ENVIRONMENT"] = "test"
os.environ["DATABASE_URL"] = os.environ.get(
    "TEST_DATABASE_URL", "postgresql+psycopg://tributario:tributario@localhost:5432/tributario_test"
)
os.environ["STORAGE_DIR"] = tempfile.mkdtemp(prefix="storage_teste_")
os.environ["SECRET_KEY"] = "chave-de-teste-" + "x" * 40

import pytest  # noqa: E402
from alembic.config import Config  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402
from sqlalchemy import text  # noqa: E402

from alembic import command  # noqa: E402
from app.core.security import gerar_hash_senha  # noqa: E402
from app.db.base import Base  # noqa: E402
from app.db.session import SessionLocal, engine  # noqa: E402
from app.main import app  # noqa: E402
from app.models import Organizacao, Usuario  # noqa: E402

SENHA = "senha-de-teste-123"
_RAIZ_BACKEND = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _alembic() -> Config:
    cfg = Config(os.path.join(_RAIZ_BACKEND, "alembic.ini"))
    cfg.set_main_option("script_location", os.path.join(_RAIZ_BACKEND, "alembic"))
    cfg.attributes["database_url"] = os.environ["DATABASE_URL"]
    return cfg


@pytest.fixture(scope="session", autouse=True)
def banco():
    """Esquema criado pela própria migração (testa a migração a cada execução)."""
    cfg = _alembic()
    command.downgrade(cfg, "base")
    command.upgrade(cfg, "head")
    yield
    command.downgrade(cfg, "base")


@pytest.fixture(autouse=True)
def limpar():
    yield
    tabelas = ", ".join(t.name for t in reversed(Base.metadata.sorted_tables))
    with engine.begin() as con:
        con.execute(text(f"TRUNCATE {tabelas} CASCADE"))


@pytest.fixture
def db():
    with SessionLocal() as s:
        yield s


def criar_usuario(db, org_nome: str, email: str, papel: str = "admin") -> Usuario:
    org = Organizacao(nome=org_nome)
    db.add(org)
    db.flush()
    u = Usuario(
        organizacao_id=org.id, nome=email.split("@")[0], email=email, senha_hash=gerar_hash_senha(SENHA), papel=papel
    )
    db.add(u)
    db.commit()
    return u


def login(client: TestClient, email: str) -> dict:
    r = client.post("/api/v1/auth/login", data={"username": email, "password": SENHA})
    assert r.status_code == 200, r.text
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


@pytest.fixture
def client():
    return TestClient(app)


@pytest.fixture
def org_a(db, client):
    u = criar_usuario(db, "Escritório A", "admin@a.com.br")
    return u, login(client, "admin@a.com.br")


@pytest.fixture
def org_b(db, client):
    u = criar_usuario(db, "Escritório B", "admin@b.com.br")
    return u, login(client, "admin@b.com.br")
