import { expect, test } from '@playwright/test';
import { randomBytes } from 'node:crypto';

const password = `UI-Test-${randomBytes(24).toString('hex')}`;

async function createOrganization(page: import('@playwright/test').Page) {
  page.on('pageerror', error => { throw error; });
  const id = `${Date.now()}-${Math.random().toString(16).slice(2)}`;
  await page.goto('/login');
  await page.getByLabel('Nome da empresa').fill(`TESTE UI ${id}`);
  await page.getByLabel('Seu nome').fill('Admin Teste UI');
  await page.getByLabel('E-mail', { exact: true }).fill(`ui-${id}@example.com`);
  await page.getByLabel(/Senha/).fill(password);
  await page.getByLabel('Criar nova empresa e usuário administrador').check();
  await Promise.all([page.waitForURL('**/dashboard'), page.getByRole('button', { name: 'Continuar' }).click()]);
  await expect(page.getByRole('heading', { name: 'Visão geral' })).toBeVisible();
  return { id, email: `ui-${id}@example.com` };
}

test('cadastro, navegação e responsividade do dashboard', async ({ page }) => {
  const account = await createOrganization(page);
  await expect(page.getByRole('heading', { name: 'Visão geral' })).toBeVisible();
  for (const [route, name] of [
    ['dashboard','Visão geral'],['campaigns','Campanhas'],['funnels','Funis'],['landing-pages','Landing pages'],
    ['questionnaires','Questionários'],['products','Produtos'],['offers','Ofertas'],['leads','Leads'],['sales','Vendas'],
    ['conversions','Conversões'],['automations','Automações'],['ai','Inteligência artificial'],['reports','Relatórios'],
    ['integrations','Integrações'],['settings','Configurações'],
  ]) {
    await page.getByRole('link', { name, exact: true }).click();
    await expect(page).toHaveURL(new RegExp(`/${route}$`));
    await expect(page.getByRole('heading', { name, exact: true })).toBeVisible();
  }
  await page.getByRole('link', { name: 'Visão geral', exact: true }).click();
  for (const label of ['Período','Campanha','Produto','Canal']) await expect(page.getByLabel(label)).toBeVisible();
  await page.setViewportSize({ width: 390, height: 844 });
  await expect(page.getByRole('heading', { name: 'Visão geral' })).toBeVisible();
  const dimensions = await page.evaluate(() => ({width: innerWidth, scroll: document.documentElement.scrollWidth}));
  expect(dimensions.scroll).toBeLessThanOrEqual(dimensions.width);
  await Promise.all([page.waitForURL('**/login'), page.getByRole('button', { name: 'Sair' }).click()]);
  await page.getByLabel('E-mail', { exact: true }).fill(account.email);
  await page.getByLabel(/Senha/).fill(password);
  await Promise.all([page.waitForURL('**/dashboard'), page.getByRole('button', { name: 'Continuar' }).click()]);
  await expect(page.getByRole('heading', { name: 'Visão geral' })).toBeVisible();
});

test('CRUD visual de produtos, campanhas e leads', async ({ page }) => {
  const { id } = await createOrganization(page);
  await page.getByRole('link', { name: 'Produtos', exact: true }).click();
  await expect(page.getByRole('heading', { name: 'Produtos', exact: true })).toBeVisible();
  await page.getByRole('button', { name: 'Cadastrar produto' }).click();
  let dialog = page.getByRole('dialog');
  await dialog.getByLabel('Nome', { exact: true }).fill(`TESTE PRODUTO ${id}`);
  await dialog.getByLabel('SKU', { exact: true }).fill(`SKU-${id}`);
  await dialog.getByLabel('Categoria', { exact: true }).fill('Teste');
  await dialog.getByLabel('Preço de venda (R$)').fill('123.45');
  await dialog.getByRole('button', { name: 'Salvar' }).click();
  await expect(page.getByText(`TESTE PRODUTO ${id}`)).toBeVisible();
  let row = page.locator('.product-card').filter({ hasText: `TESTE PRODUTO ${id}` });
  await row.getByRole('button', { name: 'Editar' }).click();
  await page.getByRole('dialog').getByLabel('Nome').fill(`TESTE PRODUTO EDITADO ${id}`);
  await page.getByRole('dialog').getByRole('button', { name: 'Salvar' }).click();
  await expect(page.getByText(`TESTE PRODUTO EDITADO ${id}`)).toBeVisible();
  row = page.locator('.product-card').filter({ hasText: `TESTE PRODUTO EDITADO ${id}` });
  await page.getByLabel('Pesquisar por nome ou SKU').fill(`SKU-${id}`);
  await expect(row).toBeVisible();
  await page.getByLabel('Filtrar categoria').selectOption('Teste');
  await page.getByLabel('Filtrar situação').selectOption('active');
  await row.getByRole('link', { name: 'Ver' }).click();
  await expect(page).toHaveURL(/\/products\/[^/]+$/);
  await expect(page.getByRole('tab', { name: 'Visão geral' })).toBeVisible();
  await page.getByRole('tab', { name: 'Ficha técnica' }).click();
  await expect(page.getByRole('heading', { name: 'Especificações' })).toBeVisible();
  await page.getByRole('link', { name: 'Produtos', exact: true }).click();
  row = page.locator('.product-card').filter({ hasText: `TESTE PRODUTO EDITADO ${id}` });
  page.once('dialog', (browserDialog) => browserDialog.accept());
  await row.getByRole('button', { name: 'Desativar' }).click();
  await expect(page.getByText(`TESTE PRODUTO EDITADO ${id}`)).toHaveCount(0);

  await page.getByRole('link', { name: 'Campanhas', exact: true }).click();
  await expect(page.getByRole('heading', { name: 'Campanhas', exact: true })).toBeVisible();
  await page.getByRole('button', { name: 'Novo registro' }).click();
  dialog = page.getByRole('dialog');
  await dialog.getByLabel('Nome').fill(`TESTE CAMPANHA ${id}`);
  await dialog.getByLabel('Canal').fill('email');
  await dialog.getByLabel('Status').fill('active');
  await dialog.getByRole('button', { name: 'Salvar' }).click();
  await expect(page.getByText(`TESTE CAMPANHA ${id}`)).toBeVisible();
  row = page.locator('tr').filter({ hasText: `TESTE CAMPANHA ${id}` });
  await row.getByRole('button', { name: 'Editar' }).click();
  await page.getByRole('dialog').getByLabel('Nome').fill(`TESTE CAMPANHA EDITADA ${id}`);
  await page.getByRole('dialog').getByRole('button', { name: 'Salvar' }).click();
  await expect(page.getByText(`TESTE CAMPANHA EDITADA ${id}`)).toBeVisible();
  row = page.locator('tr').filter({ hasText: `TESTE CAMPANHA EDITADA ${id}` });
  page.once('dialog', (browserDialog) => browserDialog.accept());
  await row.getByRole('button', { name: 'Arquivar' }).click();
  await expect(page.getByText(`TESTE CAMPANHA EDITADA ${id}`)).toHaveCount(0);

  await page.getByRole('link', { name: 'Leads', exact: true }).click();
  await expect(page.getByRole('heading', { name: 'Leads', exact: true })).toBeVisible();
  await page.getByRole('button', { name: 'Novo registro' }).click();
  dialog = page.getByRole('dialog');
  await dialog.getByLabel('Nome').fill(`TESTE LEAD ${id}`);
  await dialog.getByLabel('E-mail').fill(`lead-${id}@example.com`);
  await dialog.getByRole('button', { name: 'Salvar' }).click();
  await expect(page.getByText(`TESTE LEAD ${id}`)).toBeVisible();
  row = page.locator('tr').filter({ hasText: `TESTE LEAD ${id}` });
  await row.getByRole('button', { name: 'Editar' }).click();
  await page.getByRole('dialog').getByLabel('Nome').fill(`TESTE LEAD EDITADO ${id}`);
  await page.getByRole('dialog').getByRole('button', { name: 'Salvar' }).click();
  await expect(page.getByText(`TESTE LEAD EDITADO ${id}`)).toBeVisible();
});
