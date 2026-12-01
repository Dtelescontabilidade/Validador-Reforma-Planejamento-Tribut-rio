# Versão navegador (Fase 1)

Página única publicada no claude.ai (privada ao dono): cadastro de empresas, importação e conferência estrutural de SPED e painel.
O arquivo SPED é lido no navegador e **não sai do computador**; só a identificação e as pendências são gravadas (capacidade `db`, leitura e escrita restritas a dono/editores).

- `nucleo.js` — porte fiel de `backend/app/domain/cnpj.py` e `sped/detector.py`. **Qualquer mudança no detector Python deve ser repetida aqui.**
- `sha256.js` — SHA-256 incremental em JS puro (sem WebAssembly, por causa da política de segurança da página).
- `pagina.html` — interface; `python montar.py` gera `index.html` para publicar.

Testes:
```bash
cd backend && python -c "..."   # gera teste/*.txt e esperado.json a partir do detector Python (ver teste/comparar.js)
node web/teste/comparar.js      # JS × Python: 15 casos × 3 tamanhos de pedaço
node web/teste/sha.js           # SHA-256 × Node crypto
node web/teste/e2e.mjs          # navegador (Playwright) com armazenamento simulado
```
