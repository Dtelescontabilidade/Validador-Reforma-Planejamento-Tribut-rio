# Plataforma de Inteligência Tributária

Análise de arquivos fiscais e contábeis (SPED Fiscal, SPED Contribuições, ECD, ECF, balancetes e inventários) para:

1. **Reforma Tributária** — impactos de IBS, CBS e Imposto Seletivo, transição 2026–2033 e crédito presumido de CBS sobre estoque (art. 381 da LC 214/2025).
2. **Planejamento de regimes** — Simples Nacional × Lucro Presumido × Lucro Real.

Todo número sai de motores determinísticos testados; a IA apenas interpreta e apresenta. Toda conclusão aponta para arquivo, registro, norma e parâmetro usados.

> **Referência permanente do desenvolvimento: [`docs/ROADMAP.md`](docs/ROADMAP.md).** Leia antes de qualquer trabalho; atualize ao fim de cada entrega.

## Estado atual — v0.1.1 (Fase 1 concluída)

- Autenticação (JWT + Argon2id), papéis, isolamento por organização, trilha de auditoria
- Cadastro de empresas e estabelecimentos com CNPJ numérico e alfanumérico
- Importação com SHA-256, controle de duplicidade e armazenamento imutável
- Identificação automática de EFD ICMS/IPI, EFD-Contribuições, ECD e ECF + conferência do Bloco 9
- Modelo de dados completo (33 tabelas) pronto para as fases seguintes
- Painel com métricas reais (as de fases futuras aparecem como "disponível a partir da Fase N", nunca como zero)
- 47 testes automatizados contra PostgreSQL real

## Início rápido

```bash
cp .env.example .env          # preencha POSTGRES_PASSWORD, DATABASE_URL e SECRET_KEY
make up
make admin NOME="Meu Escritório" EMAIL=voce@exemplo.com.br ADMIN="Seu Nome"
```

- Aplicação: http://localhost:5173
- API (OpenAPI): http://localhost:8000/api/v1/docs

Instalação sem Docker, variáveis e checklist de produção: [`docs/DEPLOYMENT.md`](docs/DEPLOYMENT.md).

## Documentação

| Documento | Conteúdo |
|---|---|
| [ROADMAP](docs/ROADMAP.md) | Fases, funcionalidades, bloqueios, decisões — **fonte única de verdade** |
| [ARCHITECTURE](docs/ARCHITECTURE.md) | Camadas, módulos, motores, segurança |
| [DATABASE](docs/DATABASE.md) | Modelo de dados e convenções |
| [INTEGRATIONS](docs/INTEGRATIONS.md) | Fontes externas e o que exige autenticação ou contratação |
| [TAX_RULES](docs/TAX_RULES.md) | Regras tributárias e dúvidas abertas (D-xx) |
| [TESTING](docs/TESTING.md) | Estratégia e cenários de aceitação |
| [CHANGELOG](docs/CHANGELOG.md) | Histórico de versões |
| [DEPLOYMENT](docs/DEPLOYMENT.md) | Instalação e operação |

## Estrutura

```
backend/   FastAPI · SQLAlchemy · Alembic · Celery   (app/domain é puro e testável sem banco)
frontend/  React · TypeScript · Tailwind · Vite
docs/      documentos de controle
storage/   originais importados (fora do Git)
```
