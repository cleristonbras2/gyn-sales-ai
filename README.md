# GYN Sales AI

Plataforma independente de marketing e vendas, preparada para futura incorporação ao GYN Totem. Esta Etapa 01 fornece uma base modular; os módulos sem fluxo operacional exibem seu estado real de desenvolvimento.

## Arquitetura

- `frontend/`: Next.js App Router, React, TypeScript, Tailwind e Lucide.
- `backend/`: FastAPI, SQLAlchemy 2, Alembic e JWT.
- `backend/app/models`: entidades com UUID, timestamps e organização.
- `backend/app/api/v1`: endpoints versionados; serviços e contratos ERP desacoplados.
- `docker-compose.yml`: frontend, API e PostgreSQL.

Standalone é o modo inicial. `APP_MODE=embedded` reserva a futura incorporação; `ERP_INTEGRATION_ENABLED=false` mantém integrações externas desligadas. Os contratos em `backend/app/integrations/erp/contracts.py` não sincronizam dados.

## Iniciar

Copie `.env.example` para `.env` e defina `JWT_SECRET` com valor seguro. Execute `docker compose up --build`. Frontend: http://localhost:3002; API: http://localhost:8002/docs; PostgreSQL: localhost:5434. O frontend usa `NEXT_PUBLIC_API_URL=http://localhost:8002/api/v1`.

Para desenvolvimento local, inicie o Postgres com `docker compose up db -d`, rode `cd backend && python -m venv .venv`, ative o ambiente e instale `pip install -e '.[dev]'`; aplique `alembic upgrade head` e rode `uvicorn app.main:app --reload --port 8002`. No frontend: `cd frontend && npm install && npm run dev -- --port 3002`.

## Estado Etapa 01

Base de autenticação, cadastro inicial de organização, usuários, papéis/permissões, produtos, campanhas, leads e dashboard via API. Primeira conta organizacional é criada via `POST /api/v1/auth/register`; login via `POST /api/v1/auth/login`. Usuários são administrados na rota `/settings`, com papel Visualizador padrão. JWT bearer. Os indicadores são agregados do banco e ficam nulos/zero quando não há dados; vendas e investimento ainda não têm entidade operacional e não são estimados.

## Migrations, testes e limites

`alembic upgrade head` aplica a migration inicial; `alembic downgrade base` reverte. Backend: `pytest`. A migration cria organizações, usuários, papéis, permissões, relações, produtos, campanhas, leads, logs de auditoria e configurações de integração. O CRUD operacional possui isolamento por organização.

Esta entrega é uma fundação de Etapa 01. Testes de UI em navegador, persistência reiniciando contêiner, isolamento multiempresa e execução do Docker dependem de ambiente Docker/serviços disponíveis e devem ser rodados no Codespaces. Vendas, conversões, automações, IA, relatórios, integrações e gestão avançada de usuários ficam sinalizados como em desenvolvimento. Não contém sincronização ERP.
