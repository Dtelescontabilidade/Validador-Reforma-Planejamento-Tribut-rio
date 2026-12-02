"""Empresa de demonstração — dados FICTÍCIOS (não representam nenhum cliente)."""

from app.domain.planejamento.regimes import DadosEmpresa

EMPRESA_DEMO = DadosEmpresa(
    receita_bruta=300_000_000,  # R$ 3.000.000,00/ano — comércio varejista (SP)
    compras=165_000_000,  # R$ 1.650.000,00
    folha_clt=36_000_000,  # R$ 360.000,00
    pro_labore=12_000_000,  # R$ 120.000,00
    despesas_operacionais=25_000_000,  # R$ 250.000,00
    despesas_com_credito=15_000_000,  # R$ 150.000,00 (aluguel PJ, energia)
    aliquota_icms_saida="18",
    credito_icms_compras="18",
    rat="2",
    terceiros="5,8",
)

FORNECEDORES_DEMO = (
    {"nome": "Distribuidora (regime normal)", "preco": 10_000, "credito_icms": "18"},
    {"nome": "Fabricante (Simples Nacional)", "preco": 9_200, "credito_icms": "3"},
)
