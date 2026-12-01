import io

from sqlalchemy import select

from app.models import Escrituracao, LogAuditoria
from tests import sped_sintetico as s
from tests.conftest import criar_usuario, login

EMPRESA = {
    "razao_social": "Empresa Fictícia Ltda",
    "estabelecimento": {"cnpj": "11.222.333/0001-81", "uf": "SP", "cnae_principal": "4711302"},
}


def _upload(client, headers, conteudo: str, nome="sped.txt", empresa_id=None):
    data = {"empresa_id": empresa_id} if empresa_id else {}
    return client.post(
        "/api/v1/arquivos",
        headers=headers,
        data=data,
        files={"arquivo": (nome, io.BytesIO(conteudo.encode("latin-1")), "text/plain")},
    )


def test_health(client):
    r = client.get("/api/v1/health")
    assert r.status_code == 200 and r.json()["status"] == "ok"


def test_enums_publicados(client):
    e = client.get("/api/v1/meta/enums").json()
    assert "confirmado_fonte_oficial" in e["confianca"] and "parametro_estimado" in e["natureza_dado"]


def test_rotas_exigem_autenticacao(client):
    for rota in ("/api/v1/empresas", "/api/v1/arquivos", "/api/v1/painel/resumo", "/api/v1/auth/me"):
        assert client.get(rota).status_code == 401


def test_login_invalido_e_auditado(client, db, org_a):
    r = client.post("/api/v1/auth/login", data={"username": "admin@a.com.br", "password": "errada-123456"})
    assert r.status_code == 401
    assert db.scalar(select(LogAuditoria).where(LogAuditoria.acao == "auth.login_falhou")) is not None


def test_cadastro_de_empresa(client, org_a):
    _, h = org_a
    r = client.post("/api/v1/empresas", headers=h, json=EMPRESA)
    assert r.status_code == 201, r.text
    corpo = r.json()
    assert corpo["cnpj_raiz"] == "11222333"
    est = corpo["estabelecimentos"][0]
    assert est["matriz"] is True and est["confianca"] == "nao_confirmado" and est["fonte_cadastral"] == "manual"


def test_cnpj_invalido_rejeitado(client, org_a):
    _, h = org_a
    dados = {**EMPRESA, "estabelecimento": {"cnpj": "11.222.333/0001-82"}}
    assert client.post("/api/v1/empresas", headers=h, json=dados).status_code == 422


def test_empresa_duplicada(client, org_a):
    _, h = org_a
    client.post("/api/v1/empresas", headers=h, json=EMPRESA)
    assert client.post("/api/v1/empresas", headers=h, json=EMPRESA).status_code == 409


def test_estabelecimento_filial_e_fora_da_raiz(client, org_a):
    _, h = org_a
    emp = client.post("/api/v1/empresas", headers=h, json=EMPRESA).json()
    url = f"/api/v1/empresas/{emp['id']}/estabelecimentos"
    r = client.post(url, headers=h, json={"cnpj": s.CNPJ_FILIAL})
    assert r.status_code == 201 and r.json()["matriz"] is False
    assert client.post(url, headers=h, json={"cnpj": "11444777000161"}).status_code == 422


def test_isolamento_entre_organizacoes(client, org_a, org_b):
    _, ha = org_a
    _, hb = org_b
    emp = client.post("/api/v1/empresas", headers=ha, json=EMPRESA).json()
    arq = _upload(client, ha, s.efd_icms_ipi()).json()
    assert client.get(f"/api/v1/empresas/{emp['id']}", headers=hb).status_code == 404
    assert client.get(f"/api/v1/arquivos/{arq['id']}", headers=hb).status_code == 404
    assert client.get("/api/v1/empresas", headers=hb).json() == []
    assert client.get("/api/v1/arquivos", headers=hb).json() == []
    # a mesma empresa pode ser cadastrada de forma independente pela outra organização
    assert client.post("/api/v1/empresas", headers=hb, json=EMPRESA).status_code == 201


def test_leitor_nao_escreve(client, db):
    criar_usuario(db, "Escritório C", "leitor@c.com.br", papel="leitor")
    h = login(client, "leitor@c.com.br")
    assert client.post("/api/v1/empresas", headers=h, json=EMPRESA).status_code == 403
    assert _upload(client, h, s.efd_icms_ipi()).status_code == 403


def test_importacao_vincula_empresa_e_cria_escrituracao(client, db, org_a):
    _, h = org_a
    emp = client.post("/api/v1/empresas", headers=h, json=EMPRESA).json()
    r = _upload(client, h, s.efd_icms_ipi())
    assert r.status_code == 201, r.text
    a = r.json()
    assert a["tipo"] == "efd_icms_ipi" and a["status"] == "identificado" and a["empresa_id"] == emp["id"]
    assert a["pendencias"] == []
    esc = db.scalar(select(Escrituracao))
    assert str(esc.arquivo_vigente_id) == a["id"]


def test_retificadora_vira_vigente(client, db, org_a):
    _, h = org_a
    client.post("/api/v1/empresas", headers=h, json=EMPRESA)
    _upload(client, h, s.efd_icms_ipi(fin="0"))
    ret = _upload(client, h, s.efd_icms_ipi(fin="1")).json()
    esc = db.scalar(select(Escrituracao))
    assert str(esc.arquivo_vigente_id) == ret["id"] and len(esc.historico_arquivos) == 2


def test_arquivo_duplicado(client, org_a):
    _, h = org_a
    primeiro = _upload(client, h, s.efd_contribuicoes()).json()
    r = _upload(client, h, s.efd_contribuicoes(), nome="outro_nome.txt")
    assert r.status_code == 409 and r.json()["arquivo_id"] == primeiro["id"]


def test_arquivo_de_outra_empresa_rejeitado(client, org_a):
    _, h = org_a
    emp = client.post("/api/v1/empresas", headers=h, json=EMPRESA).json()
    r = _upload(client, h, s.efd_icms_ipi(cnpj="11444777000161"), empresa_id=emp["id"])
    assert r.status_code == 422


def test_arquivo_com_pendencias_estruturais(client, org_a):
    _, h = org_a
    r = _upload(client, h, s.remover_linha(s.efd_icms_ipi(), "|C100|"))
    assert r.status_code == 201
    a = r.json()
    assert a["status"] == "com_pendencias"
    assert {"9900_DIVERGENTE", "9999_DIVERGENTE"} <= {p["codigo"] for p in a["pendencias"]}


def test_painel_sem_valores_ficticios(client, org_a):
    _, h = org_a
    client.post("/api/v1/empresas", headers=h, json=EMPRESA)
    _upload(client, h, s.efd_icms_ipi())
    p = client.get("/api/v1/painel/resumo", headers=h).json()
    assert p["empresas_cadastradas"]["valor"] == 1 and p["arquivos_importados"]["valor"] == 1
    for futura in ("creditos_potenciais", "economia_estimada", "oportunidades_tributarias", "alertas_legislativos"):
        assert p[futura]["valor"] is None and p[futura]["disponivel_a_partir_da_fase"] is not None
