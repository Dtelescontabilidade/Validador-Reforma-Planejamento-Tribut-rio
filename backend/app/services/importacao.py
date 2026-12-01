"""Importação de arquivos: hash, duplicidade, identificação, vínculo à empresa e escrituração vigente."""

import uuid
from dataclasses import dataclass
from typing import BinaryIO

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.domain import sped
from app.domain.enums import StatusArquivo, TipoArquivo
from app.models import ArquivoImportado, Empresa, Escrituracao
from app.services import armazenamento, auditoria


class ErroImportacao(Exception):
    def __init__(self, status_code: int, mensagem: str, extra: dict | None = None):
        super().__init__(mensagem)
        self.status_code = status_code
        self.mensagem = mensagem
        self.extra = extra or {}


@dataclass
class ContextoUsuario:
    usuario_id: uuid.UUID
    organizacao_id: uuid.UUID
    ip: str | None = None


def _status(resultado: sped.ResultadoIdentificacao) -> str:
    if resultado.tipo == TipoArquivo.DESCONHECIDO.value:
        return StatusArquivo.ERRO.value
    if resultado.pendencias:
        return StatusArquivo.COM_PENDENCIAS.value
    return StatusArquivo.IDENTIFICADO.value


def importar(
    db: Session,
    ctx: ContextoUsuario,
    nome_original: str,
    conteudo: BinaryIO,
    empresa_id: uuid.UUID | None = None,
) -> ArquivoImportado:
    empresa: Empresa | None = None
    if empresa_id is not None:
        empresa = db.get(Empresa, empresa_id)
        if empresa is None or empresa.organizacao_id != ctx.organizacao_id:
            raise ErroImportacao(404, "Empresa não encontrada")

    try:
        tmp, sha, tamanho = armazenamento.receber_temporario(conteudo)
    except armazenamento.ArquivoGrandeDemais as e:
        raise ErroImportacao(413, str(e)) from e

    try:
        existente = db.scalar(
            select(ArquivoImportado).where(
                ArquivoImportado.organizacao_id == ctx.organizacao_id, ArquivoImportado.sha256 == sha
            )
        )
        if existente is not None:
            raise ErroImportacao(409, "Arquivo já importado nesta organização", {"arquivo_id": str(existente.id)})

        resultado = sped.identificar(tmp)

        if resultado.cnpj:
            raiz_arquivo = resultado.cnpj[:8]
            if empresa is not None and empresa.cnpj_raiz != raiz_arquivo:
                raise ErroImportacao(
                    422,
                    "CNPJ do arquivo não pertence à empresa informada",
                    {"cnpj_arquivo": resultado.cnpj, "cnpj_raiz_empresa": empresa.cnpj_raiz},
                )
            if empresa is None:
                empresa = db.scalar(
                    select(Empresa).where(
                        Empresa.organizacao_id == ctx.organizacao_id, Empresa.cnpj_raiz == raiz_arquivo
                    )
                )
    except BaseException:
        tmp.unlink(missing_ok=True)
        raise

    relativo = armazenamento.guardar_definitivo(tmp, ctx.organizacao_id, sha)
    arq = ArquivoImportado(
        organizacao_id=ctx.organizacao_id,
        empresa_id=empresa.id if empresa else None,
        enviado_por_id=ctx.usuario_id,
        nome_original=nome_original[:500],
        caminho_armazenamento=relativo,
        sha256=sha,
        tamanho_bytes=tamanho,
        codificacao=resultado.codificacao,
        tipo=resultado.tipo,
        status=_status(resultado),
        cnpj=resultado.cnpj,
        nome_empresarial=resultado.nome,
        uf=resultado.uf,
        data_inicial=resultado.data_inicial,
        data_final=resultado.data_final,
        versao_leiaute=resultado.versao_leiaute,
        finalidade=resultado.finalidade,
        total_linhas=resultado.total_linhas,
        contagem_registros=resultado.contagem_registros,
        cabecalho=resultado.cabecalho,
        pendencias=resultado.pendencias_dict(),
    )
    db.add(arq)
    db.flush()

    if empresa is not None and resultado.cnpj and resultado.data_inicial and resultado.data_final:
        _atualizar_escrituracao(db, empresa.id, arq)

    auditoria.registrar(
        db,
        "arquivo.importado",
        organizacao_id=ctx.organizacao_id,
        usuario_id=ctx.usuario_id,
        entidade="arquivos_importados",
        entidade_id=arq.id,
        detalhes={"sha256": sha, "tipo": arq.tipo, "cnpj": arq.cnpj, "pendencias": len(arq.pendencias)},
        ip=ctx.ip,
    )
    db.commit()
    db.refresh(arq)
    return arq


def _atualizar_escrituracao(db: Session, empresa_id: uuid.UUID, arq: ArquivoImportado) -> None:
    """O arquivo mais recente do mesmo tipo/CNPJ/período passa a ser o vigente; o anterior vai ao histórico.

    A regra fina (original × retificadora × substituta, recibo anterior) é da Fase 3 (F-026).
    """
    esc = db.scalar(
        select(Escrituracao).where(
            Escrituracao.empresa_id == empresa_id,
            Escrituracao.tipo == arq.tipo,
            Escrituracao.cnpj == arq.cnpj,
            Escrituracao.data_inicial == arq.data_inicial,
            Escrituracao.data_final == arq.data_final,
        )
    )
    entrada = {"arquivo_id": str(arq.id), "finalidade": arq.finalidade, "sha256": arq.sha256}
    if esc is None:
        db.add(
            Escrituracao(
                empresa_id=empresa_id,
                tipo=arq.tipo,
                cnpj=arq.cnpj,
                data_inicial=arq.data_inicial,
                data_final=arq.data_final,
                arquivo_vigente_id=arq.id,
                historico_arquivos=[entrada],
            )
        )
    else:
        esc.arquivo_vigente_id = arq.id
        esc.historico_arquivos = [*esc.historico_arquivos, entrada]
