# Versão navegador (Fase 1)

Página única publicada no claude.ai (privada ao dono): cadastro de empresas, importação e conferência estrutural de SPED e painel.
O arquivo SPED é lido no navegador e **não sai do computador**; só a identificação e as pendências são gravadas (capacidade `db`, leitura e escrita restritas a dono/editores).

- `simulacao.js` — porte fiel de `backend/app/domain/planejamento` (regimes, fornecedores, calendário da Reforma), com aritmética exata em BigInt.
- `planning-claro.png`, `planning-escuro.png` — logo Planning (identidade visual) com fundo transparente.
- `nucleo.js` — porte fiel de `backend/app/domain/cnpj.py` e `sped/detector.py`. **Qualquer mudança no detector Python deve ser repetida aqui.**
- `sha256.js` — SHA-256 incremental em JS puro (sem WebAssembly, por causa da política de segurança da página).
- `pagina.html` — interface; `python montar.py` gera `index.html` para publicar.

Testes (a partir da raiz do repositório):
```bash
python web/teste/gerar_casos_detector.py   # saídas de referência do detector Python
node web/teste/comparar.js                 # detector JS × Python: 15 casos × 3 tamanhos de pedaço
python web/teste/gerar_casos_simulacao.py  # saídas de referência dos motores de planejamento
node web/teste/comparar_simulacao.js       # motores JS × Python: 287 casos, ao centavo
node web/teste/sha.js                      # SHA-256 × Node crypto
python web/montar.py                       # gera index.html
node web/teste/e2e.mjs && node web/teste/e2e_sim.mjs   # navegador (Playwright) com armazenamento simulado
```
