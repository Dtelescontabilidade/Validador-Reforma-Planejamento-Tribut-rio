"""Importa todos os modelos para registrá-los no metadata (Alembic e testes)."""

from app.models.analise import (
    AcaoPlano,
    Achado,
    Diagnostico,
    LogAuditoria,
    PlanoAcao,
    Relatorio,
    Simulacao,
)
from app.models.arquivos import ArquivoImportado, ConsultaExterna, Escrituracao
from app.models.contabil import ContaContabil, SaldoContabil
from app.models.core import Empresa, EnquadramentoTributario, Estabelecimento, Organizacao, Usuario
from app.models.estoque import (
    AnaliseCreditoEstoque,
    Inventario,
    ItemAnaliseCredito,
    ItemInventario,
    ParcelaCredito,
)
from app.models.fiscal import (
    Apuracao,
    ClassificacaoTributariaProduto,
    DocumentoFiscal,
    ItemDocumentoFiscal,
    Participante,
    Produto,
)
from app.models.legislacao import (
    Dispositivo,
    Norma,
    ParametroTributario,
    RegraTributaria,
    VersaoDispositivo,
)

__all__ = [
    "Achado",
    "AcaoPlano",
    "AnaliseCreditoEstoque",
    "Apuracao",
    "ArquivoImportado",
    "ClassificacaoTributariaProduto",
    "ConsultaExterna",
    "ContaContabil",
    "Diagnostico",
    "Dispositivo",
    "DocumentoFiscal",
    "Empresa",
    "EnquadramentoTributario",
    "Escrituracao",
    "Estabelecimento",
    "Inventario",
    "ItemAnaliseCredito",
    "ItemDocumentoFiscal",
    "ItemInventario",
    "LogAuditoria",
    "Norma",
    "Organizacao",
    "ParametroTributario",
    "ParcelaCredito",
    "Participante",
    "PlanoAcao",
    "Produto",
    "RegraTributaria",
    "Relatorio",
    "SaldoContabil",
    "Simulacao",
    "Usuario",
    "VersaoDispositivo",
]
