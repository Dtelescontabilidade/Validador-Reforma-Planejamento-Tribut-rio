"""Validação de CNPJ numérico e alfanumérico.

CNPJ alfanumérico (IN RFB 2.229/2024, a partir de julho/2026): 12 posições alfanuméricas
(raiz de 8 + ordem de 4) seguidas de 2 dígitos verificadores numéricos. O cálculo do DV usa
módulo 11 com o valor de cada caractere = código ASCII − 48 (dígitos 0–9 → 0–9; A → 17 … Z → 42).
Para CNPJ só numérico o resultado é idêntico ao algoritmo tradicional.

Pendente de validação externa (F-003): conferir contra a especificação oficial publicada pela RFB.
"""

import re

_PESOS_1 = (5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2)
_PESOS_2 = (6, 5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2)
_FORMATO = re.compile(r"^[0-9A-Z]{12}[0-9]{2}$")
_SEPARADORES = re.compile(r"[.\-/\s]")


class CNPJInvalido(ValueError):
    pass


def normalizar(cnpj: str) -> str:
    """Remove máscara e converte para maiúsculas (não valida)."""
    return _SEPARADORES.sub("", cnpj or "").upper()


def _dv(base: str, pesos: tuple[int, ...]) -> int:
    soma = sum((ord(c) - 48) * p for c, p in zip(base, pesos, strict=True))
    resto = soma % 11
    return 0 if resto < 2 else 11 - resto


def calcular_dv(base12: str) -> str:
    base12 = normalizar(base12)
    if not re.fullmatch(r"[0-9A-Z]{12}", base12):
        raise CNPJInvalido("Base do CNPJ deve ter 12 caracteres alfanuméricos")
    d1 = _dv(base12, _PESOS_1)
    d2 = _dv(base12 + str(d1), _PESOS_2)
    return f"{d1}{d2}"


def validar(cnpj: str) -> str:
    """Retorna o CNPJ normalizado (14 posições) ou levanta CNPJInvalido."""
    n = normalizar(cnpj)
    if len(n) != 14:
        raise CNPJInvalido("CNPJ deve ter 14 posições")
    if not _FORMATO.match(n):
        raise CNPJInvalido("Formato inválido: 12 alfanuméricos + 2 dígitos verificadores")
    if len(set(n)) == 1:
        raise CNPJInvalido("CNPJ com todos os caracteres iguais")
    if calcular_dv(n[:12]) != n[12:]:
        raise CNPJInvalido("Dígitos verificadores não conferem")
    return n


def eh_valido(cnpj: str) -> bool:
    try:
        validar(cnpj)
        return True
    except CNPJInvalido:
        return False


def raiz(cnpj: str) -> str:
    return validar(cnpj)[:8]


def formatar(cnpj: str) -> str:
    n = validar(cnpj)
    return f"{n[:2]}.{n[2:5]}.{n[5:8]}/{n[8:12]}-{n[12:]}"


def eh_matriz(cnpj: str) -> bool:
    return validar(cnpj)[8:12] == "0001"
