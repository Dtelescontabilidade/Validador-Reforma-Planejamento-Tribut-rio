"""Gera web/index.html (página única publicada no claude.ai) a partir de pagina.html + scripts + logos Planning."""
import base64
from pathlib import Path

d = Path(__file__).parent
s = (d / "pagina.html").read_text(encoding="utf-8")
for marca, arq, nome in (("/*SHA256*/", "sha256.js", "Sha256"), ("/*NUCLEO*/", "nucleo.js", "Nucleo"),
                         ("/*SIMULACAO*/", "simulacao.js", "Simulacao")):
    js = (d / arq).read_text(encoding="utf-8").replace(f'if (typeof module !== "undefined") module.exports = {nome};', "")
    s = s.replace(marca, js)
for marca, arq in (("/*LOGO_CLARO*/", "planning-claro.png"), ("/*LOGO_ESCURO*/", "planning-escuro.png")):
    s = s.replace(marca, "data:image/png;base64," + base64.b64encode((d / arq).read_bytes()).decode())
assert "/*" + "SIMULACAO*/" not in s and "/*" + "LOGO" not in s
(d / "index.html").write_text(s, encoding="utf-8")
print(f"web/index.html gerado ({len(s) // 1024} KB)")
