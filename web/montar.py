"""Gera web/index.html (página única publicada no claude.ai) juntando pagina.html + sha256.js + nucleo.js."""
from pathlib import Path

d = Path(__file__).parent
s = (d / "pagina.html").read_text(encoding="utf-8")
for marca, arq, nome in (("/*SHA256*/", "sha256.js", "Sha256"), ("/*NUCLEO*/", "nucleo.js", "Nucleo")):
    js = (d / arq).read_text(encoding="utf-8").replace(f'if (typeof module !== "undefined") module.exports = {nome};', "")
    s = s.replace(marca, js)
(d / "index.html").write_text(s, encoding="utf-8")
print("web/index.html gerado")
