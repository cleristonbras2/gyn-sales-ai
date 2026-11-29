# Instruções do repositório

- Preserve separação entre interface, domínio, API, persistência e integrações.
- Toda consulta com dados de negócio deve limitar-se à organização autenticada.
- Mantenha endpoints sob `/api/v1`; nunca exponha segredos no frontend.
- Não habilite sincronização com o ERP sem contrato e autorização explícitos.
- Não apresente métricas vazias como resultados reais.
- Registre em README limitações relevantes e migrations reversíveis.
