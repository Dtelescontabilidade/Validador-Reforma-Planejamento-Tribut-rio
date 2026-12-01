# ARCHITECTURE.md — Arquitetura da Plataforma de Inteligência Tributária

Versão 0.1.1 · Fase 1 · atualizado em 01/12/2026

## 1. Princípios que orientam todas as decisões

| # | Princípio | Consequência na arquitetura |
|---|-----------|-----------------------------|
| P1 | **Cálculo é determinístico; IA interpreta** | Todo número sai de código Python testado (motores). A IA só chama motores como ferramentas e redige a explicação — nunca calcula nem cita norma que não esteja na base. |
| P2 | **Rastreabilidade ponta a ponta** (Regra 4) | Todo dado derivado aponta para `arquivo_id + linha + registro`; todo resultado aponta para `regra_id`/`dispositivo_id` e `parametro_id`. |
| P3 | **Natureza e confiança explícitas** (Regras 5 e 8) | Enums `NaturezaDado` e `Confianca` em todas as tabelas de resultado. Métrica inexistente é `null`, nunca `0`. |
| P4 | **Vigência temporal** (Regra 3) | Legislação e parâmetros têm intervalo de vigência; a análise de um período usa a versão vigente naquele período. |
| P5 | **Originais imutáveis; humano aprova** (Regra 7) | Arquivos armazenados somente-leitura, nomeados pelo SHA-256. Resultados nascem em `rascunho` e só viram `aprovado` por ação humana registrada. |
| P6 | **Isolamento por organização** | `organizacao_id` em toda consulta; Row-Level Security no PostgreSQL na Fase 10. |
| P7 | **Fases validadas em sequência** | Nenhum motor dependente é construído antes de o anterior ter testes com resultado esperado conhecido. |

## 2. Visão em camadas

```
┌──────────────────────────────────────────────────────────────────────────┐
│ Frontend  React + TypeScript + Tailwind  (painel, cadastros, importação, │
│           relatórios, assistente)                                        │
└───────────────▲──────────────────────────────────────────────────────────┘
                │ HTTPS / JSON (JWT)
┌───────────────┴──────────────────────────────────────────────────────────┐
│ API  FastAPI  app/api/routes/*   — autenticação, autorização, validação  │
├──────────────────────────────────────────────────────────────────────────┤
│ Serviços  app/services/*  — orquestração, transações, auditoria          │
├──────────────────────────────────────────────────────────────────────────┤
│ Domínio (puro, sem ORM)  app/domain/*                                    │
│   sped/ (interpretadores)  regras/ (motores)  calculos/  cnpj  enums     │
├──────────────────────────────────────────────────────────────────────────┤
│ Persistência  SQLAlchemy 2 + Alembic  app/models/*   → PostgreSQL 16     │
└──────────────────────────────────────────────────────────────────────────┘
        ▲                                  ▲
        │ tarefas pesadas                  │ consultas externas registradas
┌───────┴────────┐                  ┌──────┴──────────────────────────────┐
│ Worker Celery  │◄── Redis ───────►│ Integrações  app/integrations/*     │
│ (parsing,      │                  │ (CNPJ, Simples, NCM, legislação,    │
│  motores,      │                  │  Claude API) — ver INTEGRATIONS.md  │
│  relatórios)   │                  └─────────────────────────────────────┘
└────────────────┘
```

Regra de dependência: `api → services → domain`; `domain` não importa `models` nem `api`. Isso permite testar motores tributários com dados em memória, sem banco.

## 3. Diagrama dos módulos

```mermaid
flowchart LR
  subgraph ENTRADA["Entrada de dados"]
    M1[1 Cadastro de empresas]
    M2[2 Importação de arquivos]
    M3[3 Interpretadores SPED]
    M4[4 Processamento contábil]
    M5[5 Processamento fiscal]
  end
  subgraph INTEL["Inteligência"]
    M6[6 Inteligência cadastral]
    M7[7 Fornecedores e clientes]
    M8[8 Produtos e NCM]
    M9[9 Motor de legislação]
    M10[10 Benefícios fiscais]
  end
  subgraph MOTORES["Motores de cálculo (determinísticos)"]
    M11[11 Análise de estoque]
    M12[12 Créditos tributários]
    M13[13 Reforma Tributária]
    M14[14 Planejamento de regimes]
    M15[15 Simuladores]
  end
  subgraph SAIDA["Saída"]
    M16[16 Relatórios]
    M17[17 Apresentações]
    M18[18 Assistente IA]
  end
  subgraph TRANSV["Transversais"]
    M19[19 Monitoramento legislativo]
    M20[20 Segurança e auditoria]
  end

  M1 --> M6
  M2 --> M3 --> M4 & M5
  M5 --> M7 & M8
  M6 --> M7
  M9 --> M8 & M10 & M11 & M12 & M13 & M14
  M8 --> M11 --> M12
  M7 --> M13
  M4 --> M14
  M12 & M13 & M14 --> M15
  M15 --> M16 --> M17
  M16 -.consulta.-> M18
  M12 & M13 & M14 -.ferramentas.-> M18
  M19 --> M9
  M20 -.-> ENTRADA & INTEL & MOTORES & SAIDA
```

### Mapeamento módulo → pacote → fase

| Módulo | Pacote | Fase |
|---|---|---|
| 1 Cadastro de empresas | `api/routes/empresas.py`, `models/core.py` | 1 ✅ (manual) / 2 (consulta oficial) |
| 2 Importação de arquivos | `services/importacao.py`, `services/armazenamento.py` | 1 ✅ |
| 3 Interpretadores SPED | `domain/sped/` (`detector.py` ✅, `efd_icms_ipi/`, `efd_contribuicoes/`, `ecd/`, `ecf/`) | 1 (identificação) / 3 |
| 4 Processamento contábil | `domain/contabil/`, `models/contabil.py` | 3 |
| 5 Processamento fiscal | `domain/fiscal/`, `models/fiscal.py` | 3–4 |
| 6 Inteligência cadastral | `integrations/cnpj/` | 2 |
| 7 Fornecedores e clientes | `domain/participantes/` | 2–4 |
| 8 Produtos e NCM | `domain/produtos/`, `integrations/ncm/` | 4 |
| 9 Motor de legislação | `domain/legislacao/`, `models/legislacao.py` | 6 (base mínima antecipada na 5) |
| 10 Benefícios fiscais | `domain/regras/beneficios/` | 4–6 |
| 11 Análise de estoque | `domain/estoque/` | 5 |
| 12 Créditos | `domain/regras/credito_estoque.py`, `models/estoque.py` | 5 |
| 13 Reforma Tributária | `domain/reforma/` | 7 |
| 14 Planejamento | `domain/planejamento/` (simples, presumido, real) | 8 |
| 15 Simuladores | `domain/simuladores/` | 7–8 |
| 16 Relatórios | `services/relatorios/` | 9 |
| 17 Apresentações | `services/apresentacoes/` (python-pptx) | 9 |
| 18 Assistente IA | `services/assistente/` | 9 |
| 19 Monitoramento legislativo | `workers/monitoramento.py` | 6 |
| 20 Segurança e auditoria | `core/security.py`, `services/auditoria.py`, `models/analise.py::LogAuditoria` | 1 ✅ (base) / 10 |

Pacotes sem ✅ ainda não existem no repositório; são criados na fase indicada.

## 4. Fluxo de processamento de um arquivo

```mermaid
sequenceDiagram
  participant U as Usuário
  participant API
  participant ST as Armazenamento
  participant DET as Detector (domínio)
  participant DB as PostgreSQL
  participant W as Worker
  U->>API: POST /arquivos (multipart)
  API->>ST: grava temporário + SHA-256 (limite de tamanho)
  API->>DB: SHA-256 já existe na organização? → 409 duplicado
  API->>DET: identifica tipo, CNPJ, período, versão; confere 9900/9999
  API->>DB: ArquivoImportado (status identificado / com_pendencias / erro) + LogAuditoria
  API-->>U: 201 + pendências estruturais
  Note over W: Fase 3+
  W->>ST: lê original (somente leitura)
  W->>DB: registros normalizados com arquivo_id+linha+registro
  W->>DB: Escrituracao (versão vigente: original x retificadora)
```

Arquivos pequenos são identificados de forma síncrona (leitura em fluxo, linha a linha). A interpretação completa (Fase 3) roda no worker: arquivos de EFD com milhões de linhas não podem bloquear a requisição.

## 5. Motores determinísticos e regras

Cada motor é uma função pura: `entrada tipada + regras vigentes + parâmetros vigentes → resultado + memória de cálculo`.

```
ResultadoItem = {
  valor: Decimal,
  confianca: Confianca,
  fundamentos: [dispositivo_id],
  parametros: [parametro_id],
  evidencias: [{arquivo_id, linha, registro}],
  memoria: {passo: valor, ...},
  pendencias: [...]
}
```

- **Precisão:** `Decimal` em todo o domínio; colunas `NUMERIC(18,2)` para valores e `NUMERIC(18,6)` para quantidades/valores unitários. Um teste impede colunas `FLOAT`.
- **Arredondamento:** definido por regra (ex.: `ROUND_HALF_EVEN` vs. truncamento) e registrado na memória de cálculo — pendente de validação por tributo (TAX_RULES.md, D-08).
- **Versionamento:** cada análise grava `versao_motor` e `versao_regras`. Recalcular gera nova análise; a anterior é preservada.
- **Sem duplicidade (Regra 9):** créditos são chaveados por `(análise, item de inventário, hipótese legal)` com restrição única no banco; o motor recusa apropriar a mesma base duas vezes e exclui itens com crédito ordinário já apropriado.

## 6. Segurança e isolamento

| Tema | Fase 1 (implementado) | Fase 10 (planejado) |
|---|---|---|
| Autenticação | JWT HS256 com expiração; senhas Argon2id; mínimo 10 caracteres | MFA, refresh token rotativo, bloqueio por tentativas |
| Autorização | Papéis `admin/gestor/analista/leitor`; escrita exige ≥ analista | Permissão por empresa/carteira |
| Isolamento | Filtro por `organizacao_id` em todas as rotas; recurso de outra organização responde 404; teste automatizado de isolamento | Row-Level Security no PostgreSQL como segunda barreira |
| Arquivos | Nome físico = SHA-256; permissão 0440; caminho validado contra traversal | Criptografia em repouso (chave por organização), antivírus, retenção |
| Auditoria | `log_auditoria` (login, falha de login, criação, importação) | Papel do banco sem UPDATE/DELETE na tabela; exportação para SIEM |
| Segredos | Somente via variáveis de ambiente; `SECRET_KEY` obrigatória em staging/produção; senha do CLI pedida no terminal | Cofre de segredos |
| IA | `AI_ENABLED=false` por padrão | Envio mínimo (agregados), consentimento por organização, registro de cada chamada |

## 7. Assistente com IA (desenho, implementação na Fase 9)

O assistente usa a API Claude com *tool use*. As ferramentas expostas são consultas e motores do próprio sistema (`consultar_credito_estoque(empresa)`, `listar_achados(empresa, categoria)`, `comparar_regimes(simulacao_id)`, `buscar_dispositivo(rotulo)`), que devolvem resultados já calculados com origem. O prompt de sistema proíbe números e normas que não venham de uma ferramenta, e a resposta exibe a origem de cada número. Dados brutos de documentos fiscais não são enviados; apenas agregados necessários à pergunta.

## 8. Tecnologias e bibliotecas

| Camada | Escolha | Motivo |
|---|---|---|
| Linguagem backend | Python 3.12+ | Ecossistema de dados; exigência do projeto |
| API | FastAPI, Pydantic v2 | Tipagem, validação, OpenAPI automático |
| ORM / migrações | SQLAlchemy 2.0, Alembic | Migrações versionadas; `alembic check` detecta divergência modelo x banco |
| Banco | PostgreSQL 16 | JSONB, particionamento, RLS |
| Fila | Celery + Redis | Processamento de arquivos grandes fora da requisição |
| Processamento de dados | Polars (Fase 3) | Volume de EFD (milhões de linhas) com baixo uso de memória |
| Planilhas | openpyxl (Fase 5) | Modelo de inventário com validações |
| Relatórios | python-docx, python-pptx, ReportLab/WeasyPrint, openpyxl (Fase 9) | DOCX, PPTX, PDF, XLSX editáveis |
| Autenticação | PyJWT, argon2-cffi | Padrões atuais |
| Frontend | React 18, TypeScript, Vite, Tailwind CSS 3, React Router | Exigência do projeto |
| Gráficos | Recharts (Fase 9) | Componentes React declarativos |
| IA | SDK `anthropic` (Fase 9) | API Claude |
| Testes | pytest, httpx/TestClient; Vitest/Playwright (frontend, Fase 9) | |
| Qualidade | ruff | |

## 9. Estrutura de pastas

```
inteligencia-tributaria/
├── README.md
├── docker-compose.yml        # db, redis, api, worker, web
├── Makefile
├── .env.example              # nunca versionar .env
├── docs/                     # ROADMAP, ARCHITECTURE, DATABASE, INTEGRATIONS, TAX_RULES, TESTING, CHANGELOG, DEPLOYMENT
├── storage/                  # originais importados (fora do git)
├── backend/
│   ├── pyproject.toml
│   ├── Dockerfile
│   ├── alembic.ini
│   ├── alembic/versions/     # 0001_esquema_inicial.py
│   ├── app/
│   │   ├── main.py           # FastAPI, health, meta/enums
│   │   ├── cli.py            # criar-organizacao
│   │   ├── core/             # config, security
│   │   ├── db/               # base declarativa, sessão
│   │   ├── domain/           # PURO: enums, cnpj, sped/detector (+ motores nas próximas fases)
│   │   ├── models/           # ORM: core, arquivos, fiscal, estoque, contabil, legislacao, analise
│   │   ├── schemas/          # Pydantic
│   │   ├── services/         # importacao, armazenamento, auditoria
│   │   ├── api/              # deps (auth/papéis) e routes (auth, empresas, arquivos, painel)
│   │   └── workers/          # Celery
│   └── tests/                # 47 testes (PostgreSQL real) + gerador SPED sintético
└── frontend/
    ├── package.json, vite.config.ts, tailwind.config.js
    └── src/ (App, components/Layout, pages/Login|Painel|Empresas|Arquivos, lib/api.ts)
```
