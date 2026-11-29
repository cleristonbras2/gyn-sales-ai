# GYN Sales AI — status da Etapa 01

Atualizado em 29/11/2026. Branch `feature/product-workspace`, última validação `1c5246f`; base `57edee6`.

## Produtos P01/P02

- Catálogo em cards e tabela com pesquisa por nome/SKU, filtros por categoria/situação, paginação e ações para visualizar, editar e inativar.
- Formulário dividido em identificação, informações comerciais, técnicas e materiais digitais. Imagens, vídeos e documentos são endereços URL; upload binário não está incluído.
- Ambiente `/products/{id}` com visão geral e ficha técnica. As outras abas comerciais são navegáveis e estão marcadas como em desenvolvimento.
- API mantém escopo por organização, SKU único por organização e validação organizacional para vínculo de campanhas a produtos.
- Migration reversível `0003_product_workspace` adiciona os campos novos e a associação opcional de campanhas a produtos. O downgrade remove esses campos, portanto deve seguir processo de backup antes de ser usado em banco com novos dados.
- Não foram incluídos dados comerciais fictícios. Os testes E2E criam organizações, produtos, campanhas e leads identificados como `TESTE` em banco efêmero.
- P03 não iniciado. Nenhum merge realizado.

## Testes comprovados para a branch

- `frontend`: `npm run build` — aprovado localmente; rotas `/[module]` e `/products/[id]` geradas.
- `backend`: `python -m pytest -q` com SQLite isolado — **7 aprovados**, 1 aviso de depreciação Starlette/httpx.
- Migration: upgrade até `0003_product_workspace`, downgrade para `0002_lead_attribution` e upgrade novamente, em banco SQLite temporário isolado — aprovado.
- `git diff --check` — sem erros.
- GitHub Actions no commit `1c5246f`: backend/PostgreSQL e migrations, frontend build, browser E2E Chromium e Compose smoke — **4 jobs aprovados**. O E2E cobre cadastro/login/logout, navegação das 15 abas, viewport móvel, CRUD de produtos/campanhas/leads, busca, filtro e ficha técnica. O smoke usa ambiente e volume efêmeros de CI, não o banco do Codespace.
- Na primeira execução, o E2E encontrou rótulo duplicado no catálogo vazio e o Compose smoke verificava a porta antiga. As correções foram incluídas no commit `1c5246f`; a nova execução passou.

## Codespace e dados persistentes

- Codespace `improved-system-rv67v9xq9jrfw7j` foi retomado. O VS Code mostra branch `feature/product-workspace*`, com alterações locais não commitadas em `.devcontainer/devcontainer.json` e `docker-compose.yml`; os encaminhamentos visíveis são 3003, 3002 e 8002.
- O código remoto do Codespace ainda não foi atualizado para o commit `1c5246f`. Não foi possível confirmar no ambiente o `docker compose ps`, logs, estado do PostgreSQL ou a migration aplicada.
- A tentativa de abrir o link privado do frontend no navegador integrado não confirmou a página servida. Não tratar o link como funcional até sincronizar a branch, conferir as alterações locais, rodar `bash scripts/dev/diagnose.sh` e `bash scripts/dev/start.sh`, e testar o health check no Codespace.
- A CI usa PostgreSQL efêmero; ela não valida segredos, persistência, permissões ou reinicialização no volume real do Codespace. Não lemos nem alteramos credenciais persistentes, não executamos `down -v` e não removemos volumes.
- PR #1 segue aberto; a branch de produto foi publicada separadamente e não foi mesclada.

## Pendências antes da aprovação visual/funcional

1. Sincronizar com segurança o Codespace com `feature/product-workspace`, preservando primeiro as alterações locais prévias de encaminhamento.
2. Executar diagnóstico e inicialização no Codespace atual sem alterar ou excluir volumes.
3. Confirmar PostgreSQL, migration 0003, health checks e acesso autenticado pela porta privada 3003.
4. Fazer revisão visual e funcional da página `/products` no Codespace.

Até essas verificações, P01/P02 está implementado e testado em local/CI, mas aguarda validação operacional e aprovação visual no Codespace.
