# CHANGELOG.md

Formato: [Keep a Changelog](https://keepachangelog.com/pt-BR/) · versionamento semântico.

## [0.2.0] — 2026-12-01 — Identidade Planning e simulações

### Adicionado
- Identidade visual Planning na versão navegador: Nunito, teal #00C896, logo (claro/escuro), tabelas com cabeçalho teal e linhas alternadas.
- Motores de planejamento em `backend/app/domain/planejamento` (referência) e `web/simulacao.js` (porte idêntico, 287 casos): Simples Nacional (Anexo I, teto, sublimite), Lucro Presumido (trimestral, LC 224/2025), Lucro Real (trimestral, PIS/COFINS não cumulativo), INSS, ICMS; custo efetivo por fornecedor conforme o regime do comprador; calendário legal da Reforma 2026–2033 com ICMS e PIS/COFINS em R$ pelas frações da lei.
- Aba Simulações com empresa de demonstração (fictícia), três cenários prontos, edição dos dados, memória de cálculo e fundamento legal por tributo.
- 11 testes do motor com resultados calculados à mão; comparação JS × Python ao centavo; teste de navegador das simulações.

### Não incluído (decisão: só lei firme)
- Valores de CBS/IBS (aguardam alíquotas de referência), simulador de preços e crédito de estoque do art. 381 (aguarda D-01 a D-09).

## [0.1.2] — 2026-12-01 — Versão navegador

### Adicionado
- Versão navegador em `web/` (página no claude.ai, privada): cadastro de empresas, importação e conferência estrutural de SPED, painel. Detector e validação de CNPJ portados para JS, idênticos ao Python em 15 casos; SHA-256 incremental em JS puro.

## [0.1.1] — 2026-12-01 — Montagem do programa

O código da Fase 1 não estava disponível em repositório; foi remontado integralmente a partir de ARCHITECTURE.md e DATABASE.md, e versionado em Git.

### Adicionado
- Repositório Git local com todo o código, documentos de controle em `docs/` e `.gitignore` que bloqueia `.env`, `storage/` e dados reais.
- Teste de papel `leitor` sem permissão de escrita e teste de retificadora como escrituração vigente.
- Página de Arquivos mostra as pendências estruturais de cada arquivo.

### Alterado
- Detector SPED: arquivo sem 0000 sempre recebe a pendência `SEM_0000`; linhas fora do padrão listadas até 50, com total consolidado (evita registros gigantes para arquivos inválidos).
- Suíte de testes: 47 testes (antes 43).
- Lint com limite de 120 colunas; migração gerada automaticamente dispensada do limite.

### Documentação
- `ROADMAP.md` (r3/r4): código publicado no GitHub (Dtelescontabilidade/Validador-Reforma-Planejamento-Tribut-rio); F-000 concluída; B-01 resolvida; B-08 aberta (repositório público).

## [0.1.0] — 2026-12-01 — Fase 1: Arquitetura

### Adicionado
- Arquitetura em camadas (API → serviços → domínio puro → persistência) e documentação completa em `docs/`.
- Modelo de dados com 33 tabelas (cadastro, arquivos, fiscal, estoque/créditos, contábil, legislação versionada, análises, auditoria) e migração `0001`.
- Autenticação JWT, hash Argon2id, papéis de usuário e isolamento por organização.
- CLI `python -m app.cli criar-organizacao`.
- Cadastro manual de empresas e estabelecimentos com validação de CNPJ numérico e alfanumérico.
- Importação de arquivos: SHA-256, duplicidade por organização, armazenamento somente-leitura.
- Detector SPED: EFD ICMS/IPI, EFD-Contribuições, ECD (versão via I010) e ECF; conferência de 9900 e 9999; suporte a Latin-1, UTF-8 e BOM; assinatura digital após 9999 ignorada.
- Painel com métricas reais; métricas de fases futuras retornam nulo.
- Worker Celery com tarefa `arquivos.reidentificar`.
- Frontend React/TypeScript/Tailwind: login, painel, empresas, arquivos (com pendências por arquivo).
- Infraestrutura: docker-compose (PostgreSQL 16, Redis 7, API, worker, web), Dockerfile, Makefile, `.env.example`.

### Registrado para validação
- Regra EST-01 (art. 381 LC 214/2025) em `TAX_RULES.md` com 9 dúvidas abertas (D-01 a D-09).
