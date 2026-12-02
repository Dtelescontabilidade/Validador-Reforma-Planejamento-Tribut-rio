# TESTING.md — Estratégia de testes

Atualizado em 01/12/2026 · v0.2.0 · **58 testes de backend passando** (PostgreSQL 16 real) + testes de equivalência e de navegador da versão web

## 1. Como executar

```bash
# Banco de teste dedicado (nunca o de desenvolvimento)
export TEST_DATABASE_URL=postgresql+psycopg://tributario:tributario@localhost:5432/tributario_test
cd backend && pytest            # suíte completa (o esquema é criado pela própria migração Alembic)
ruff check app tests alembic    # lint
alembic upgrade head && alembic downgrade base && alembic upgrade head && alembic check
cd ../frontend && npm run build # checagem de tipos + build
```

## 2. Suíte atual (Fase 1)

| Arquivo | Testes | Cobre |
|---|---|---|
| `test_cnpj.py` | 15 | DV numérico e alfanumérico (exemplo RFB 12.ABC.345/01DE-35), DV com letra, máscaras, minúsculas, sequências repetidas, tamanhos inválidos, caractere especial, formatação, raiz e matriz |
| `test_detector.py` | 12 | Identificação dos 4 tipos SPED; retificadora; versão da ECD via I010; UTF-8 com BOM; assinatura após 9999; CNPJ inválido e alfanumérico no 0000; arquivo truncado; linha removida (9900 e 9999 divergentes); arquivo desconhecido; hash estável |
| `test_api.py` | 16 | Health, enums, autenticação obrigatória, login inválido auditado, cadastro, CNPJ inválido, duplicidade, filial e estabelecimento fora da raiz, **isolamento entre organizações**, papel leitor sem escrita, importação com vínculo e escrituração, retificadora vira vigente, duplicidade de arquivo, empresa divergente, pendências, painel sem valores fictícios |
| `test_planejamento.py` | 11 | Simples (empresa demo, sublimite, teto), Presumido (empresa demo e LC 224 com CSLL a partir de abril), Real (PIS/COFINS não cumulativo, IRPJ/CSLL trimestral), fornecedores por regime, calendário da Reforma — **todos com valores calculados à mão** |
| `test_modelo.py` | 4 | Nenhuma coluna FLOAT; tabelas de resultado com `confianca`; rastreabilidade `arquivo_id/linha/registro`; natureza e vigência dos parâmetros |

Os arquivos SPED dos testes são **sintéticos** (`tests/sped_sintetico.py`), com CNPJ fictício de DV válido e Bloco 9 coerente.

## 3. Versão navegador (`web/teste/`)

| Teste | Resultado em 01/12/2026 |
|---|---|
| `comparar.js` — detector JS × Python | 15 casos × 3 tamanhos de pedaço, idênticos |
| `comparar_simulacao.js` — motores JS × Python | 287 casos (77 regimes, 180 fornecedores, 30 calendários), idênticos ao centavo |
| `sha.js` — SHA-256 × Node crypto | 27 amostras × 4 tamanhos; 64 MB em ~0,6 s |
| `e2e.mjs` / `e2e_sim.mjs` — Playwright, desktop e celular, claro e escuro | Sem erros de JavaScript; sem rolagem horizontal da página |

## 4. Verificações executadas na montagem de 01/12/2026

| Verificação | Resultado |
|---|---|
| `pytest` contra PostgreSQL 16 | 47 aprovados |
| Migração `upgrade → downgrade → upgrade → check` | Sem divergência; 33 tabelas |
| `ruff check` | Sem apontamentos |
| `npm run build` (TypeScript estrito) | Sem erros |
| Fluxo ponta a ponta (API real + worker Celery + Redis + frontend) | CLI criou organização; login; cadastro; 4 uploads identificados; arquivo corrompido marcado com 2 pendências; tarefa `arquivos.reidentificar` executada pelo worker; telas conferidas em navegador |
| `docker compose` | Arquivo validado; **imagens não construídas** (ambiente sem Docker daemon) — validar na primeira execução local |

## 5. Pirâmide planejada

| Nível | Ferramenta | Conteúdo |
|---|---|---|
| Unitário (domínio) | pytest | Cada registro SPED por versão; cada regra tributária com casos de borda; arredondamento |
| Propriedades | hypothesis (Fase 3) | Parser nunca perde linhas; soma dos itens = totalizadores |
| Integração | pytest + PostgreSQL | Pipeline arquivo → tabelas → motor → resultado |
| Golden files | pytest | Arquivo real anonimizado + resultado esperado aprovado por especialista; qualquer diferença falha |
| API | TestClient | Permissões, isolamento, contratos |
| Frontend | Vitest, Playwright (Fase 9) | Fluxos principais |
| Aceitação | Especialista tributário | Assinatura de cada cenário abaixo |

## 6. Cenários de aceitação (Seção 23 do escopo)

| # | Cenário | Fases | Resultado esperado definido por |
|---|---|---|---|
| 1 | Empresa do Lucro Presumido | 3, 5, 8 | Especialista |
| 2 | Empresa do Lucro Real | 3, 8 | Especialista |
| 3 | Empresa do Simples Nacional (inclusive regime regular IBS/CBS) | 2, 8 | Especialista |
| 4 | Produtos monofásicos | 4, 5 | Especialista |
| 5 | Produtos sujeitos à ST | 4, 5 | Especialista |
| 6 | Produtos tributados normalmente | 4, 5 | Especialista |
| 7 | Produtos com alíquota zero (exclusão do art. 381, § 1º) | 4, 5 | Especialista |
| 8 | Produtos importados (PIS/COFINS-Importação pagos) | 5 | Especialista |
| 9 | Estoque misto | 5 | Especialista |
| 10 | Documentos fiscais incompletos | 3, 5 | Pendências esperadas |
| 11 | Divergências entre SPEDs | 4 | Achados esperados |
| 12 | Múltiplos estabelecimentos | 3, 5 | Especialista |

Regra: nenhum motor é considerado pronto porque a tela funciona; ele está pronto quando reproduz, ao centavo, os resultados esperados aprovados.

## 7. Dados reais

Arquivos de clientes usados em testes devem ser anonimizados (CNPJ/CPF/nomes substituídos de forma consistente) por script próprio antes de entrar no repositório. Arquivos não anonimizados nunca são versionados (`.gitignore` bloqueia `storage/` e `dados_reais/`).
