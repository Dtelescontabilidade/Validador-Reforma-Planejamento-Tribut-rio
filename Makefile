.PHONY: up down logs migrate test lint check build-web admin

up:            ## sobe db, redis, api (com migrações), worker e web
	docker compose up -d --build

down:
	docker compose down

logs:
	docker compose logs -f api worker

migrate:
	cd backend && alembic upgrade head

test:          ## testes contra PostgreSQL (TEST_DATABASE_URL)
	cd backend && pytest

lint:
	cd backend && ruff check app tests alembic

check:         ## migração ida/volta + divergência modelo x banco
	cd backend && alembic upgrade head && alembic downgrade base && alembic upgrade head && alembic check

build-web:
	cd frontend && npm run build

admin:         ## make admin NOME="Escritório" EMAIL=voce@exemplo.com.br ADMIN="Seu Nome"
	docker compose exec api python -m app.cli criar-organizacao --nome "$(NOME)" --admin-email "$(EMAIL)" --admin-nome "$(ADMIN)"
