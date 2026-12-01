# DATABASE.md — Modelo de dados

PostgreSQL 16 · migração `0001_esquema_inicial` · 33 tabelas · atualizado em 01/12/2026

## 1. Convenções

- **Chaves:** UUID v4 em todas as tabelas (evita enumeração e facilita consolidação entre ambientes).
- **Valores:** `NUMERIC(18,2)` (monetário), `NUMERIC(18,6)` (quantidade e valor unitário), `NUMERIC(9,4)` (alíquotas). Proibido `FLOAT` — garantido por teste (`tests/test_modelo.py`).
- **Enumerações:** armazenadas como texto (`VARCHAR(40)`), valores em `snake_case` (`app/domain/enums.py`). Adicionar valor não exige migração de tipo.
- **Semiestruturado:** `JSONB` apenas para evidências, pendências, memória de cálculo e cabeçalhos — nunca para valores que entram em cálculo.
- **Datas:** `DATE` para competência e vigência; `TIMESTAMPTZ` para eventos.
- **Nomes de constraints:** convenção fixa (`pk_`, `fk_`, `uq_`, `ix_`) para migrações previsíveis.
- **Mudança de esquema:** somente por migração Alembic; `alembic check` no CI garante que modelo e banco não divergem.

## 2. Diagrama entidade-relacionamento (núcleo)

```mermaid
erDiagram
  ORGANIZACOES ||--o{ USUARIOS : possui
  ORGANIZACOES ||--o{ EMPRESAS : analisa
  ORGANIZACOES ||--o{ ARQUIVOS_IMPORTADOS : recebe
  EMPRESAS ||--o{ ESTABELECIMENTOS : tem
  EMPRESAS ||--o{ ENQUADRAMENTOS_TRIBUTARIOS : "por ano"
  EMPRESAS ||--o{ ESCRITURACOES : tem
  ARQUIVOS_IMPORTADOS ||--o{ ESCRITURACOES : "versão vigente"
  EMPRESAS ||--o{ PARTICIPANTES : relaciona
  EMPRESAS ||--o{ PRODUTOS : cadastra
  PRODUTOS ||--o{ CLASSIFICACOES_TRIBUTARIAS_PRODUTO : classifica
  EMPRESAS ||--o{ DOCUMENTOS_FISCAIS : escritura
  DOCUMENTOS_FISCAIS ||--o{ ITENS_DOCUMENTO_FISCAL : contem
  PRODUTOS ||--o{ ITENS_DOCUMENTO_FISCAL : referencia
  EMPRESAS ||--o{ INVENTARIOS : declara
  INVENTARIOS ||--o{ ITENS_INVENTARIO : contem
  INVENTARIOS ||--o{ ANALISES_CREDITO_ESTOQUE : "analisado por"
  ANALISES_CREDITO_ESTOQUE ||--o{ ITENS_ANALISE_CREDITO : detalha
  ITENS_INVENTARIO ||--o{ ITENS_ANALISE_CREDITO : avalia
  ANALISES_CREDITO_ESTOQUE ||--o{ PARCELAS_CREDITO : "12 parcelas"
  NORMAS ||--o{ DISPOSITIVOS : contem
  DISPOSITIVOS ||--o{ VERSOES_DISPOSITIVO : "vigência"
  DISPOSITIVOS ||--o{ PARAMETROS_TRIBUTARIOS : fundamenta
  REGRAS_TRIBUTARIAS }o--o{ DISPOSITIVOS : "fundamentos (JSONB)"
  EMPRESAS ||--o{ DIAGNOSTICOS : recebe
  DIAGNOSTICOS ||--o{ ACHADOS : identifica
  EMPRESAS ||--o{ PLANOS_ACAO : tem
  PLANOS_ACAO ||--o{ ACOES_PLANO : contem
  ACHADOS ||--o{ ACOES_PLANO : origina
```

## 3. Tabelas por domínio

### Multi-inquilino e cadastro (`models/core.py`)
| Tabela | Finalidade | Observações |
|---|---|---|
| `organizacoes` | Escritório contábil ou empresa usuária (inquilino) | Raiz do isolamento |
| `usuarios` | Usuários, papel, hash Argon2id | E-mail único global |
| `empresas` | Empresa analisada (raiz do CNPJ, 8 posições, alfanumérica) | Única por `(organizacao, cnpj_raiz)` — dois escritórios podem analisar a mesma empresa de forma independente |
| `estabelecimentos` | Matriz e filiais (CNPJ 14 posições), CNAEs, endereço, IE/IM | `fonte_cadastral`, `consulta_externa_id`, `confianca` |
| `enquadramentos_tributarios` | Regime IRPJ e PIS/COFINS por ano-calendário, opção regime regular IBS/CBS | `evidencias` e `divergencias` (Seção 8: nunca concluir só pelo 0110) |

### Arquivos (`models/arquivos.py`)
| Tabela | Finalidade |
|---|---|
| `arquivos_importados` | Original imutável: SHA-256 (único por organização), tipo, CNPJ, período, versão, finalidade, contagem por registro, pendências estruturais |
| `escrituracoes` | Escrituração consolidada por empresa/tipo/CNPJ/período apontando o arquivo vigente (original x retificadora) e o histórico |
| `consultas_externas` | Log de toda consulta a fonte externa com resposta bruta — prova de que a consulta foi realizada (Regra 1) |

### Fiscal (`models/fiscal.py`)
| Tabela | Origem SPED | Observações |
|---|---|---|
| `participantes` | 0150 + documentos | Tipos múltiplos; `situacao_ibs_cbs` com vigência (Seção 5.1) |
| `produtos` | 0200 (Fiscal e Contribuições), H010, planilha | `divergencias_cadastro` entre escriturações |
| `classificacoes_tributarias_produto` | Motor (Fase 4) | Por tributo e vigência; `regra_id`, `confianca`, `status_revisao` |
| `documentos_fiscais` | C100 / A100 | Alto volume: sem timestamps; índice `(empresa, data)`; candidata a particionamento por ano |
| `itens_documento_fiscal` | C170 / A170 | CST ICMS/IPI/PIS/COFINS, CFOP, bases e valores, natureza da base de crédito |
| `apuracoes` | E110, E200/E210, E500/E510, M200/M600, N500–N660 | Valores por registro em JSONB tipado; índice `(empresa, tributo, período)` |

### Estoque e créditos (`models/estoque.py`)
| Tabela | Finalidade |
|---|---|
| `inventarios` | Cabeçalho do inventário (H005 ou planilha): data, motivo, valor declarado x soma dos itens |
| `itens_inventario` | H010 (+H020/H030) ou linha do modelo XLSX; campos 11–28 do modelo em `dados_complementares` |
| `analises_credito_estoque` | Execução do motor do art. 381: versões de motor e regras, premissas, totais (potencial / validado / aprovado), revisão |
| `itens_analise_credito` | Por item: destinação, tratamento na aquisição, importado, hipótese legal, elegibilidade, base, percentual, crédito, fundamentos, memória, pendências, confiança. Único por `(análise, item, hipótese legal)` — Regra 9 |
| `parcelas_credito` | Cronograma de 12 parcelas: competência, valor, saldo inicial, utilizado, saldo final, prazo de utilização |

### Contábil (`models/contabil.py`)
| Tabela | Finalidade |
|---|---|
| `contas_contabeis` | Plano de contas (I050), referencial (I051) e `grupo_padrao` para mapear planos diferentes |
| `saldos_contabeis` | I150/I155 e balancetes mensais/acumulados por centro de custo e fonte |

### Legislação (`models/legislacao.py`)
| Tabela | Finalidade |
|---|---|
| `normas` | Norma (tipo, número, ano, órgão, URL oficial, revogação) |
| `dispositivos` | Artigo/parágrafo/inciso com hierarquia (`pai_id`) e tributos afetados |
| `versoes_dispositivo` | Texto com vigência, hash, norma alteradora, URL e data de captura |
| `regras_tributarias` | Regra executável versionada, ligada aos dispositivos, com validador profissional |
| `parametros_tributarios` | Alíquotas/percentuais/prazos com vigência e **natureza** (legal, estimado, premissa) |

### Análises e governança (`models/analise.py`)
`diagnosticos`, `achados` (evidência + fundamento + confiança), `simulacoes` (entradas marcadas com natureza do dado, parâmetros, resultados, memória), `planos_acao`, `acoes_plano` (sempre ligadas a um `achado` — Seção 16), `relatorios`, `log_auditoria` (somente inserção).

## 4. Consultas temporais (legislação e parâmetros)

```sql
-- Parâmetro vigente em uma data
SELECT * FROM parametros_tributarios
WHERE codigo = :codigo
  AND vigencia_inicio <= :data
  AND (vigencia_fim IS NULL OR vigencia_fim >= :data);
```
Fase 6: constraint de exclusão (`btree_gist`) impedindo vigências sobrepostas para o mesmo código.

## 5. Volume e desempenho (planejado)

- `documentos_fiscais` e `itens_documento_fiscal`: particionamento declarativo por ano a partir da Fase 3; carga via `COPY` em lote pelo worker.
- Índices por `empresa_id` em todas as tabelas-filhas; índices compostos por período.
- Contagem de registros por tipo já gravada em `arquivos_importados.contagem_registros` (evita reler o arquivo).

## 6. Isolamento (Fase 10)

Row-Level Security em todas as tabelas com `organizacao_id` ou `empresa_id`, usando `SET app.organizacao_id` por transação. A aplicação conecta com papel sem `BYPASSRLS`; `log_auditoria` sem `UPDATE/DELETE`.

## 7. Comandos

```bash
cd backend
alembic upgrade head          # aplica
alembic downgrade base        # desfaz (testado)
alembic revision --autogenerate -m "descricao"
alembic check                 # falha se modelo e banco divergirem
```
