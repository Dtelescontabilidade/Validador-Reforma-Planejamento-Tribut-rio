import uuid
from datetime import date, datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator

from app.domain import cnpj as cnpj_mod


class ORM(BaseModel):
    model_config = ConfigDict(from_attributes=True)


# ---------- autenticação ----------
class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class UsuarioOut(ORM):
    id: uuid.UUID
    nome: str
    email: EmailStr
    papel: str
    organizacao_id: uuid.UUID


# ---------- empresas ----------
class EstabelecimentoIn(BaseModel):
    cnpj: str
    cnae_principal: str | None = Field(default=None, pattern=r"^\d{7}$")
    cnaes_secundarios: list[str] = []
    logradouro: str | None = None
    municipio: str | None = None
    codigo_municipio_ibge: str | None = Field(default=None, pattern=r"^\d{7}$")
    uf: str | None = Field(default=None, pattern=r"^[A-Z]{2}$")
    cep: str | None = Field(default=None, pattern=r"^\d{8}$")
    inscricao_estadual: str | None = None
    inscricao_municipal: str | None = None

    @field_validator("cnpj")
    @classmethod
    def _cnpj(cls, v: str) -> str:
        try:
            return cnpj_mod.validar(v)
        except cnpj_mod.CNPJInvalido as e:
            raise ValueError(str(e)) from e


class EstabelecimentoOut(ORM):
    id: uuid.UUID
    cnpj: str
    matriz: bool
    cnae_principal: str | None
    cnaes_secundarios: list[str]
    municipio: str | None
    uf: str | None
    inscricao_estadual: str | None
    inscricao_municipal: str | None
    situacao_cadastral: str | None
    fonte_cadastral: str
    confianca: str


class EmpresaIn(BaseModel):
    razao_social: str = Field(min_length=2, max_length=300)
    nome_fantasia: str | None = None
    natureza_juridica: str | None = None
    data_abertura: date | None = None
    observacoes: str | None = None
    estabelecimento: EstabelecimentoIn


class EmpresaOut(ORM):
    id: uuid.UUID
    cnpj_raiz: str
    razao_social: str
    nome_fantasia: str | None
    natureza_juridica: str | None
    data_abertura: date | None
    criado_em: datetime
    estabelecimentos: list[EstabelecimentoOut]


# ---------- arquivos ----------
class ArquivoOut(ORM):
    id: uuid.UUID
    empresa_id: uuid.UUID | None
    nome_original: str
    sha256: str
    tamanho_bytes: int
    tipo: str
    status: str
    cnpj: str | None
    nome_empresarial: str | None
    uf: str | None
    data_inicial: date | None
    data_final: date | None
    versao_leiaute: str | None
    finalidade: str | None
    total_linhas: int | None
    contagem_registros: dict[str, int]
    pendencias: list[dict]
    criado_em: datetime


# ---------- painel ----------
class Metrica(BaseModel):
    valor: int | float | None
    disponivel_a_partir_da_fase: int | None = None


class PainelOut(BaseModel):
    empresas_cadastradas: Metrica
    arquivos_importados: Metrica
    arquivos_com_pendencias: Metrica
    processamentos_realizados: Metrica
    diagnosticos_concluidos: Metrica
    analises_pendentes: Metrica
    oportunidades_tributarias: Metrica
    creditos_potenciais: Metrica
    economia_estimada: Metrica
    alertas_legislativos: Metrica
    planejamentos_em_andamento: Metrica
    arquivos_por_tipo: dict[str, int]
