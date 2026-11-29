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

Copie `.env.example` para `.env`, substitua os valores de exemplo por valores aleatórios e mantenha esse arquivo fora do Git. Use uma senha PostgreSQL hexadecimal gerada por `openssl rand -hex 32` (URL-safe) e uma chave JWT independente gerada por `openssl rand -hex 48`. `DATABASE_URL` deve usar exatamente o mesmo usuário, senha e banco do serviço PostgreSQL. `JWT_SECRET` precisa ter ao menos 32 caracteres. O Compose não tem credenciais padrão e falha quando as variáveis não são definidas. No Codespaces, salve os valores em **Settings → Codespaces → Secrets**; a senha do PostgreSQL persistido só pode ser rotacionada depois de alterar a senha da role no banco, sem recriar o volume.

Execute `docker compose config --quiet` e `docker compose up -d --build`. Frontend: http://localhost:3002; API: http://localhost:8002/docs. O PostgreSQL fica apenas na rede interna do Compose, sem porta publicada no host. O frontend usa `NEXT_PUBLIC_API_URL=/api/v1` e o proxy interno do Next.js.

Para desenvolvimento local, com `.env` preenchido, rode `docker compose up db -d`, depois `cd backend && python -m venv .venv`, ative o ambiente e instale `pip install -e '.[dev]'`; aplique `alembic upgrade head` e rode `uvicorn app.main:app --reload --port 8002`. No frontend: `cd frontend && npm install && npm run dev -- --port 3002`.

## Estado Etapa 01

Base de autenticação, cadastro inicial de organização, usuários, papéis/permissões, produtos, campanhas, leads e dashboard via API. Primeira conta organizacional é criada via `POST /api/v1/auth/register`; login via `POST /api/v1/auth/login`. Usuários são administrados na rota `/settings`, com papel Visualizador padrão. JWT bearer. Os indicadores são agregados do banco e ficam nulos/zero quando não há dados; vendas e investimento ainda não têm entidade operacional e não são estimados.

## Migrations, testes e limites

`alembic upgrade head` aplica a migration inicial; `alembic downgrade base` reverte. Backend: `pytest`. A migration cria organizações, usuários, papéis, permissões, relações, produtos, campanhas, leads, logs de auditoria e configurações de integração. O CRUD operacional possui isolamento por organização.

Esta entrega é uma fundação de Etapa 01. Os filtros do dashboard usam datas e os vínculos lead/campanha/produto; métricas de receita, visitas, vendas e taxas seguem indisponíveis porque os módulos operacionais que as alimentariam não estão implementados. Vendas, conversões, automações, IA, relatórios, integrações e gestão avançada de usuários ficam sinalizados como em desenvolvimento. Não contém sincronização ERP.

## Verificações

`backend/tests` executa testes de autenticação, permissões, isolamento e CRUD; quando `TEST_DATABASE_URL` aponta para PostgreSQL, a suíte usa esse banco de teste, e por padrão usa SQLite em memória. A migration 0002 acrescenta atribuição opcional de campanha e produto aos leads. O workflow `.github/workflows/ci.yml` valida migrations e testes em PostgreSQL e cria o build de produção do frontend em cada push/PR.

O arquivo `docs/STATUS.md` acompanha o que foi comprovado no Codespace principal e o que ainda depende da rotação segura da senha persistida e de reinicialização controlada dos serviços.
