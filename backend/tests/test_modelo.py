"""Garantias estruturais do modelo de dados (Regras 4, 5, 8 e precisão decimal)."""

from sqlalchemy import Float

import app.models  # noqa: F401
from app.db.base import Base


def test_nenhuma_coluna_float():
    flutuantes = [
        f"{t.name}.{c.name}"
        for t in Base.metadata.tables.values()
        for c in t.columns
        if isinstance(c.type, Float) and not getattr(c.type, "asdecimal", False)
    ]
    assert flutuantes == []


def test_tabelas_de_resultado_tem_confianca():
    resultado = [
        "estabelecimentos",
        "enquadramentos_tributarios",
        "participantes",
        "classificacoes_tributarias_produto",
        "itens_analise_credito",
        "achados",
        "simulacoes",
    ]
    sem = [t for t in resultado if "confianca" not in Base.metadata.tables[t].columns]
    assert sem == []


def test_rastreabilidade_arquivo_linha_registro():
    derivadas = [
        "documentos_fiscais",
        "itens_documento_fiscal",
        "apuracoes",
        "inventarios",
        "itens_inventario",
        "saldos_contabeis",
    ]
    faltando = [
        t for t in derivadas if not {"arquivo_id", "linha", "registro"} <= set(Base.metadata.tables[t].columns.keys())
    ]
    assert faltando == []


def test_parametros_tem_natureza_e_vigencia():
    cols = set(Base.metadata.tables["parametros_tributarios"].columns.keys())
    assert {"natureza", "vigencia_inicio", "vigencia_fim", "dispositivo_id"} <= cols
