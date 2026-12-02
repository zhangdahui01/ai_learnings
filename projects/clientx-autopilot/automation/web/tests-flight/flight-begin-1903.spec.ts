import { expect, scenario } from '../support/bdd';
import { Flight } from '../pages/flight';

scenario('flight-begin-1903', async ({ page, bdd }) => {
  const f = new Flight(page);
  let url = '';
  await bdd.Given('控制台在托管环境中打开，停在 1903 年', async () => { await f.open({ hosted: true }); await expect(f.year()).toHaveText('1903'); url = page.url(); });
  await bdd.When('玩家点「BEGIN FLIGHT」', async () => { await f.beginFlight(); });
  await bdd.Then('报纸页面「The Wright Brothers」在当前页面里打开，地址没有跳走', async () => {
    await expect(page.frameLocator('#personal-frame').getByRole('heading', { name: 'The Wright Brothers' })).toBeVisible({ timeout: 30_000 });
    expect(page.url()).toBe(url); });
  await bdd.Then('点「Back to Flight Console」后回到控制台', async () => {
    await page.frameLocator('#personal-frame').getByRole('link', { name: /Back to Flight Console/i }).click();
    await expect(page.locator('#personal-frame')).toHaveCount(0); await expect(f.year()).toBeVisible(); expect(page.url()).toBe(url); });
});
