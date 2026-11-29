# GYN Sales AI — status da Etapa 01

Atualizado em 29/11/2026, branch `feature/product-workspace`, base `57edee6`.

## Produtos P01/P02 — implementação em revisão

- Catálogo com cards/tabela, busca local por nome/SKU, filtros por categoria/situação, paginação, imagem/URL principal, status, SKU, categoria, preço e ações para ver/editar/inativar.
- Cadastro organizado em identificação, dados comerciais, dados técnicos e materiais digitais; JSON inválido retorna mensagem junto ao formulário. Imagens e documentos usam URLs; upload binário não foi incluído.
- Ambiente `/products/{id}` com visão geral e ficha técnica operacionais. As demais abas comerciais são navegáveis e identificadas como em desenvolvimento.
- Migration `0003_product_workspace` adiciona, sem tornar campos legados obrigatórios, os campos de produto e o vínculo opcional de campanhas a produtos. Downgrade reversível no esquema; campos novos são descartados no downgrade.
- API mantém escopo por organização, SKU único por organização, filtro/paginação no endpoint e validação de vínculo campanha/produto dentro da organização. As abas globais permanecem disponíveis.
- Atualizado Compose/Dev Container para frontend externo 3003 e API 8002, portas privadas. O dif de encaminhamento pré-existente no checkout foi preservado.
- Validação local nesta retomada: `git diff --check` executado sem erros. Build, testes backend, migration, E2E, CI e Codespace ainda precisam ser executados para esta branch; não há resultado a declarar ainda.
- Etapa P03 não iniciada. Não houve merge.

## Estabilização do ambiente em andamento

- Dev Container separado dos serviços de runtime: workspace com Python 3.12, Node 22, Docker CLI/Compose, `curl`, `psql` e `procps`; serviços do app iniciam pelo `postStartCommand`, já em runtime com acesso aos Secrets do Codespaces.
- Compose ganhou nome de projeto estável `gyn-sales-ai`, health checks de PostgreSQL, FastAPI e Next.js, dependências `service_healthy` e reinício automático dos três serviços. O PostgreSQL segue interno e mantém o volume nomeado existente `postgres_data`.
- Adicionados scripts `start`, `diagnose`, `stop`, `recover` e validador de variáveis que nunca imprime credenciais. O recovery recusa criar banco/volume caso não encontre contêiner PostgreSQL existente.
- A configuração passou nos quatro jobs do GitHub Actions para o commit `a659831`: backend/PostgreSQL/migrations, build frontend, browser E2E e Compose smoke. O smoke validou inicialização, saúde da API/PostgreSQL, parada/recuperação, identidade preservada do volume e versão de migration inalterada.
- O Codespace principal ainda precisa de rebuild do Dev Container para receber essa configuração. Nenhum Codespace foi reconstruído nesta etapa; nenhum volume ou credencial foi alterado.
- Nesta retomada, `git diff --check` e a validação estrutural do JSON do Dev Container foram executados localmente. Docker CLI/Compose, Python funcional e GitHub CLI não estão disponíveis neste Windows; os testes de execução foram realizados nos runners isolados do GitHub Actions, sem acesso ao Codespace ou seus dados persistentes.
- O workflow verifica a configuração e helpers, executa testes de backend em PostgreSQL efêmero, build e browser E2E; o smoke de Compose valida recuperação preservando o mesmo volume e a mesma versão de migration. Esses runners não acessam dados persistentes do Codespace.

## Implementação nesta branch

- Compose exige configuração explícita de senha PostgreSQL, URL de conexão e segredo JWT; remove senha padrão e segredo efêmero. O PostgreSQL fica somente na rede privada do Compose.
- Dashboard aplica filtros de datas, campanha, produto e canal. Leads podem receber vínculos opcionais com campanha e produto, validados dentro da organização.
- Migration inicial registra o esquema original; `0002_lead_attribution` acrescenta os vínculos, com downgrade reversível.
- CRUD visual com formulários, validação e estados de erro/carregamento para produtos, campanhas e leads.
- Health check consulta PostgreSQL e informa a versão atual do Alembic. CORS configurável aceita o host padrão do Codespaces.
- CI foi configurado para executar migrations e testes em PostgreSQL efêmero, build Next.js e testes de navegador Chromium.

## Verificações locais executadas

- Backend: `pytest` — **6 aprovados**, 1 aviso de depreciação Starlette/httpx.
- Alembic: upgrade `0001_initial` → `0002_lead_attribution`, downgrade para `0001_initial` e upgrade para head novamente em SQLite isolado; colunas confirmadas em cada etapa.
- Next.js: build de produção **aprovado** após as alterações.
- Playwright Chromium: **2 aprovados** — cadastro de organização/admin, login/logout, navegação nas 15 abas, filtros visíveis, viewport móvel de 390 px, CRUD de produto (criar/editar/inativar), campanha (criar/editar/arquivar) e lead (criar/editar).
- Git: `git diff --check` sem erros. Arquivos `.env` não rastreados pelo Git.

## Codespace e segurança operacional

- A sessão do Codespace principal abriu no VS Code, mas o terminal remoto disponível é um shell mínimo sem Docker, Compose, Python ou curl. Assim, não foi possível inspecionar o daemon, logs dos containers, PostgreSQL persistente ou migrations instaladas no ambiente ativo.
- Em 29/11/2026, as URLs públicas informadas responderam HTTP 404 para `/login`, `/dashboard` (frontend) e `/health` (backend); o Codespace não está servindo a aplicação nesses endereços neste momento.
- Nenhuma variável/credencial do Codespace foi lida, alterada ou publicada; nenhuma senha administrativa foi alterada e nenhum serviço/volume ativo foi reiniciado ou removido.
- A rotação de senha PostgreSQL exige executar `ALTER ROLE` na instância atual antes de alterar os segredos `POSTGRES_PASSWORD`/`DATABASE_URL`. Não atualizar apenas as variáveis nem recriar o volume.
- Os testes funcionais usaram banco SQLite local isolado com contas e registros marcados `TESTE`; não tocaram nos dados comerciais do Codespace.
- A persistência no PostgreSQL do Codespace após reinicialização, o segredo JWT efetivamente carregado e o isolamento nesse banco ainda precisam de verificação remota.
- CI PostgreSQL é efêmero e não comprova estado dos volumes nem credenciais persistentes do Codespace.

## Situação

**Validação de código local concluída. Etapa 01 ainda pendente de confirmação do ambiente persistente Codespaces e do resultado do GitHub Actions.** Não iniciar a Etapa 02 até resolver esses itens.
