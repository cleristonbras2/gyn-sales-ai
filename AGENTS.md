# Instruções do repositório

- Preserve separação entre interface, domínio, API, persistência e integrações.
- Toda consulta com dados de negócio deve limitar-se à organização autenticada.
- Mantenha endpoints sob `/api/v1`; nunca exponha segredos no frontend.
- Não habilite sincronização com o ERP sem contrato e autorização explícitos.
- Não apresente métricas vazias como resultados reais.
- Registre em README limitações relevantes e migrations reversíveis.
- Nunca use credenciais padrão ou gere JWT_SECRET efêmero; exija variáveis seguras e persistentes.
- Mantenha PostgreSQL sem porta publicada; acesso aos dados deve passar pela API autenticada.
- Ao alterar modelos, crie migration nova e teste upgrade/downgrade sem apagar volumes.
- Rode `backend/tests`, `frontend` Playwright E2E e `npm run build` antes de publicar mudanças.
- Atualize `docs/STATUS.md` com evidências verificadas e bloqueios atuais.
