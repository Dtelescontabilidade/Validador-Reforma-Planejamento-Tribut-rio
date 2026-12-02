"""Motores determinísticos de planejamento (Fase 8, parcial) — referência para a versão navegador."""

from app.domain.planejamento.demo import EMPRESA_DEMO, FORNECEDORES_DEMO
from app.domain.planejamento.fornecedores import comparar_fornecedores, custo_efetivo
from app.domain.planejamento.reforma import calendario
from app.domain.planejamento.regimes import DadosEmpresa, comparar

__all__ = [
    "DadosEmpresa",
    "comparar",
    "calendario",
    "custo_efetivo",
    "comparar_fornecedores",
    "EMPRESA_DEMO",
    "FORNECEDORES_DEMO",
]
