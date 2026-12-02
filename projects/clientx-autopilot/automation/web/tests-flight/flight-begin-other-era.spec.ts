import { expect, scenario } from '../support/bdd';
import { Flight } from '../pages/flight';

scenario('flight-begin-other-era', async ({ page, bdd }) => {
  const f = new Flight(page);
  await bdd.Given('控制台已打开，切到 1947 年', async () => { await f.open(); await f.goToYear('1947'); });
  await bdd.When('玩家点「BEGIN FLIGHT」', async () => { await f.beginFlight(); });
  await bdd.Then('起飞确认卡显示 1947 和「8,000 m」', async () => {
    await expect(page.locator('#status')).toBeVisible(); await expect(page.locator('#statusYear')).toHaveText('1947');
    await expect(page.locator('#statusText')).toContainText('8,000 m'); });
  await bdd.Cleanup('玩家点「Return to console」关掉卡片', async () => { await page.getByRole('button', { name: 'Return to console' }).click(); await expect(page.locator('#status')).toBeHidden(); });
});
