# DEPLOYMENT.md — Instalação, configuração e implantação

## 1. Desenvolvimento com Docker (recomendado)

Pré-requisitos: Docker e Docker Compose.

```bash
cp .env.example .env
# edite .env: POSTGRES_PASSWORD, DATABASE_URL (mesma senha) e SECRET_KEY
python -c "import secrets; print(secrets.token_urlsafe(48))"   # gera SECRET_KEY
make up                                   # db, redis, api (aplica migrações), worker, web
make admin NOME="Meu Escritório" EMAIL=voce@exemplo.com.br ADMIN="Seu Nome"   # pede a senha
```
- Frontend: http://localhost:5173
- API e documentação OpenAPI: http://localhost:8000/api/v1/docs

> A construção das imagens ainda não foi verificada fora do ambiente de desenvolvimento (ROADMAP B-07). Se `make up` falhar, use a seção 2.

## 2. Desenvolvimento sem Docker

Pré-requisitos: Python 3.12+, Node 20+, PostgreSQL 16, Redis 7.

```bash
# banco
createuser tributario -P && createdb -O tributario tributario && createdb -O tributario tributario_test

# backend
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
cp ../.env.example .env        # ajuste DATABASE_URL (host localhost), REDIS_URL e SECRET_KEY
alembic upgrade head
python -m app.cli criar-organizacao --nome "Escritório" --admin-email admin@exemplo.com.br --admin-nome "Admin"
uvicorn app.main:app --reload                       # terminal 1
celery -A app.workers.celery_app worker -l info     # terminal 2

# frontend
cd ../frontend && npm install && npm run dev        # terminal 3
```

## 3. Variáveis de ambiente

| Variável | Obrigatória | Descrição |
|---|---|---|
| `ENVIRONMENT` | sim | `development`, `test`, `staging` ou `production` |
| `DATABASE_URL` | sim | `postgresql+psycopg://usuario:senha@host:5432/banco` |
| `REDIS_URL` | sim | Broker e backend do Celery |
| `SECRET_KEY` | sim em staging/produção | ≥ 32 caracteres; sem ela o app recusa iniciar fora de dev |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | não | Padrão 60 |
| `CORS_ORIGINS` | não | Lista JSON de origens do frontend |
| `STORAGE_DIR` | sim | Diretório dos originais importados (volume persistente e com backup) |
| `MAX_UPLOAD_MB` | não | Padrão 512 |
| `CNPJ_PROVIDER`, `CNPJ_PROVIDER_TOKEN` | Fase 2 | Ver INTEGRATIONS.md |
| `AI_ENABLED`, `ANTHROPIC_API_KEY` | Fase 9 | IA desligada por padrão |

## 4. Checklist de produção (detalhado na Fase 10)

- [ ] HTTPS obrigatório (proxy reverso) e cabeçalhos de segurança
- [ ] `SECRET_KEY` e credenciais em cofre de segredos; rotação definida
- [ ] Papel do banco da aplicação sem superusuário e sem `BYPASSRLS`; RLS ativo
- [ ] `log_auditoria` sem permissão de UPDATE/DELETE para a aplicação
- [ ] Armazenamento de arquivos criptografado, com backup e política de retenção (LGPD)
- [ ] Backup do PostgreSQL com teste de restauração periódico
- [ ] Workers escalados separadamente da API; limites de memória por tarefa
- [ ] Monitoramento: health check `/api/v1/health`, logs centralizados, alertas de fila
- [ ] Documentação OpenAPI protegida ou desabilitada (já desabilitada com `ENVIRONMENT=production`)
- [ ] Frontend servido como build estático (`npm run build`), não pelo servidor de desenvolvimento
- [ ] Revisão LGPD: base legal, contratos de operador, canal do titular

## 5. Manutenção

- Migrações: sempre via `alembic revision --autogenerate`, revisadas manualmente, testadas com downgrade.
- Atualização de regras tributárias: nunca editar regra validada; criar nova versão em `regras_tributarias` com nova vigência.
- Atualização de leiautes SPED: adicionar especificação da nova versão + arquivo de teste; versões antigas permanecem.
