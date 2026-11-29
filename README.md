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

Execute `bash scripts/dev/start.sh` para validar a configuração, compilar os serviços e aguardar os health checks. Frontend: http://localhost:3003; API: http://localhost:8002/docs. O PostgreSQL fica apenas na rede interna do Compose, sem porta publicada no host. O frontend usa `NEXT_PUBLIC_API_URL=/api/v1` e o proxy interno do Next.js.

### GitHub Codespaces

O Dev Container mantém um workspace de desenvolvimento separado dos contêineres de runtime. Ele fornece Python 3.12, Node 22, Docker CLI/Compose, `curl`, `psql` e ferramentas de processo. Ao iniciar ou retomar o Codespace, `postStartCommand` executa `scripts/dev/start.sh`; o Compose inicia PostgreSQL, API e frontend, com a API aguardando o banco saudável e o frontend aguardando a API saudável. As portas 3003 (frontend) e 8002 (API) são encaminhadas como privadas. A porta 3002 fica reservada como compatibilidade legada e não é publicada pelo Compose.

Configure `POSTGRES_PASSWORD`, `DATABASE_URL` e `JWT_SECRET` em **Codespaces Secrets** antes de iniciar a aplicação. Os valores não são armazenados na imagem nem no repositório. Para usar um banco já persistido, `POSTGRES_PASSWORD` precisa corresponder à senha atual da role; alterar somente o segredo não altera a senha armazenada no PostgreSQL. `DATABASE_URL` deve usar esse mesmo valor, percent-encoded quando necessário. O verificador mostra apenas nomes e erros, nunca os valores. Se houver divergência, a inicialização falha sem tentar redefinir credenciais ou apagar volumes.

Comandos operacionais, executados na raiz do checkout:

```bash
bash scripts/dev/start.sh     # inicia ou atualiza serviços e aguarda saúde
bash scripts/dev/diagnose.sh  # verifica ferramentas, segredos por presença, contêineres e HTTP
bash scripts/dev/stop.sh      # para os três serviços sem remover o volume
bash scripts/dev/recover.sh   # reutiliza PostgreSQL existente; não cria banco/volume
```

`start.sh` serve para a primeira inicialização e para atualizar os serviços. `recover.sh` só recupera um contêiner PostgreSQL já existente; se não o encontrar, para e solicita inspeção antes de qualquer criação. Para reconfigurações do Dev Container, use **Codespaces: Rebuild Container** depois que as alterações forem aceitas no PR. Isso reconstrói o ambiente de ferramentas e não executa comandos de remoção de volume.

Para desenvolvimento local, com `.env` preenchido, rode `docker compose up db -d`, depois `cd backend && python -m venv .venv`, ative o ambiente e instale `pip install -e '.[dev]'`; aplique `alembic upgrade head` e rode `uvicorn app.main:app --reload --port 8002`. No frontend: `cd frontend && npm install && npm run dev -- --port 3003`.

## Estado Etapa 01

Base de autenticação, cadastro inicial de organização, usuários, papéis/permissões, produtos, campanhas, leads e dashboard via API. Primeira conta organizacional é criada via `POST /api/v1/auth/register`; login via `POST /api/v1/auth/login`. Usuários são administrados na rota `/settings`, com papel Visualizador padrão. JWT bearer. Os indicadores são agregados do banco e ficam nulos/zero quando não há dados; vendas e investimento ainda não têm entidade operacional e não são estimados.

### Produtos P01/P02

A rota `/products` oferece catálogo em cards ou tabela, pesquisa por nome/SKU, filtros locais de categoria e situação, paginação e ações de consulta/edição/inativação. O cadastro cobre identificação, dados comerciais, campos técnicos flexíveis e URLs de mídia/documentos; os arquivos permanecem hospedados externamente. A rota `/products/{id}` oferece visão geral e ficha técnica operacionais. As abas de marketing, público, criativos, campanhas, funis, landing pages, questionários, ofertas, automações, IA e resultados exibem seu estado de desenvolvimento.

O modelo de produto aceita SKU opcional, único por organização, e inclui identificador externo para futura integração. Campanhas podem ser vinculadas a um produto; `product_id` é opcional para manter compatibilidade com registros existentes. A migration `0003_product_workspace` adiciona os campos comerciais/técnicos e a relação campanha-produto; seu downgrade remove esses campos/índices/relação, portanto faça backup conforme o processo operacional antes de qualquer downgrade em banco com dados novos.

## Migrations, testes e limites

`alembic upgrade head` aplica a migration inicial; `alembic downgrade base` reverte. Backend: `pytest`. A migration cria organizações, usuários, papéis, permissões, relações, produtos, campanhas, leads, logs de auditoria e configurações de integração. O CRUD operacional possui isolamento por organização.

Esta entrega é uma fundação de Etapa 01. Os filtros do dashboard usam datas e os vínculos lead/campanha/produto; métricas de receita, visitas, vendas e taxas seguem indisponíveis porque os módulos operacionais que as alimentariam não estão implementados. Vendas, conversões, automações, IA, relatórios, integrações e gestão avançada de usuários ficam sinalizados como em desenvolvimento. Não contém sincronização ERP.

## Verificações

`backend/tests` executa testes de autenticação, permissões, isolamento e CRUD; quando `TEST_DATABASE_URL` aponta para PostgreSQL, a suíte usa esse banco de teste, e por padrão usa SQLite em memória. As migrations 0002 e 0003 acrescentam atribuição opcional de campanha/produto a leads e campanhas e os campos do catálogo de produtos. O workflow `.github/workflows/ci.yml` valida migrations e testes em PostgreSQL, o build de produção do frontend e E2E no Chromium em pushes às branches `main`, `validation/**` e `feature/**`, além de PRs para `main`.

O arquivo `docs/STATUS.md` acompanha o que foi comprovado no Codespace principal e o que ainda depende da rotação segura da senha persistida e de reinicialização controlada dos serviços.
