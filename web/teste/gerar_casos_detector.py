"""Gera web/teste/*.txt e esperado.json a partir do detector Python (referência para comparar.js)."""
import dataclasses
import json
import sys
from pathlib import Path

raiz = Path(__file__).resolve().parents[2] / "backend"
sys.path.insert(0, str(raiz))
from app.domain.sped import identificar  # noqa: E402
from tests import sped_sintetico as s  # noqa: E402

aqui = Path(__file__).parent
casos = {
    "icms": s.efd_icms_ipi().encode("latin-1"),
    "icms_ret": s.efd_icms_ipi(fin="1").encode("latin-1"),
    "contrib": s.efd_contribuicoes().encode("latin-1"),
    "ecd": s.ecd().encode("latin-1"),
    "ecf": s.ecf(retif="S").encode("latin-1"),
    "bom_utf8": b"\xef\xbb\xbf" + s.efd_icms_ipi().encode("utf-8"),
    "assinatura": s.ecd().encode("latin-1") + b"SBRCAAAA\x00\x01\x02assinatura\xff\xfe",
    "cnpj_inv": s.efd_icms_ipi(cnpj="11222333000182").encode("latin-1"),
    "cnpj_alfa": s.efd_icms_ipi(cnpj=s.CNPJ_ALFA).encode("latin-1"),
    "truncado": s.truncar_antes_do_9999(s.efd_icms_ipi()).encode("latin-1"),
    "linha_removida": s.remover_linha(s.efd_icms_ipi(), "|C100|").encode("latin-1"),
    "desconhecido": "isto não é um SPED\nlinha 2\n".encode("latin-1"),
    "muitas_fora": ("lixo\n" * 80).encode(),
    "lf_sem_cr": s.ecf().replace("\r\n", "\n").encode("latin-1"),
    "sem_quebra_final": s.efd_contribuicoes().rstrip("\r\n").encode("latin-1"),
}
out = {}
for nome, conteudo in casos.items():
    p = aqui / f"{nome}.txt"
    p.write_bytes(conteudo)
    r = identificar(p)
    d = dataclasses.asdict(r)
    d["data_inicial"] = r.data_inicial.isoformat() if r.data_inicial else None
    d["data_final"] = r.data_final.isoformat() if r.data_final else None
    d.pop("sha256")
    out[nome] = d
(aqui / "esperado.json").write_text(json.dumps(out, ensure_ascii=False, indent=1, sort_keys=True), encoding="utf-8")
print(f"{len(out)} casos gerados")
