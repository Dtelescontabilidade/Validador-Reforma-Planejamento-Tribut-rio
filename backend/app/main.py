from fastapi import APIRouter, FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app import __version__
from app.api.routes import arquivos, auth, empresas, painel
from app.core.config import get_settings
from app.domain.enums import TODAS


def criar_app() -> FastAPI:
    s = get_settings()
    docs = None if s.environment == "production" else f"{s.api_prefix}/docs"
    app = FastAPI(
        title="Plataforma de Inteligência Tributária",
        version=__version__,
        docs_url=docs,
        openapi_url=f"{s.api_prefix}/openapi.json" if docs else None,
    )
    app.add_middleware(
        CORSMiddleware,
        allow_origins=s.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    api = APIRouter(prefix=s.api_prefix)

    @api.get("/health", tags=["sistema"])
    def health() -> dict:
        return {"status": "ok", "versao": __version__, "ambiente": s.environment}

    @api.get("/meta/enums", tags=["sistema"])
    def enums() -> dict:
        return {nome: [m.value for m in e] for nome, e in TODAS.items()}

    for r in (auth.router, empresas.router, arquivos.router, painel.router):
        api.include_router(r)
    app.include_router(api)
    return app


app = criar_app()
