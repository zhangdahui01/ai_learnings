import { expect, scenario } from '../support/bdd';
import { Flight } from '../pages/flight';

scenario('flight-begin-other-era', async ({ page, bdd }) => {
  const f = new Flight(page);
  await bdd.Given('控制台已打开，切到 1947 年', async () => { await f.open(); await f.goToYear('1947'); });
  await bdd.When('玩家点「BEGIN FLIGHT」', async () => { await f.beginFlight(); });
  await bdd.Then('进入 1947 年的「Piston fighter」驾驶舱', async () => {
    await expect(page.locator('#sim-overlay')).toBeVisible(); await expect(f.aircraft()).toHaveText('Piston fighter'); await expect(page.locator('#sim-era')).toHaveText('1947'); });
  await bdd.Then('从 8,000 米左右的高空巡航开始，右上角显示「CRUISE」', async () => {
    expect(await f.state<number>('alt')).toBeGreaterThan(6000); await expect(f.pill()).toContainText('CRUISE'); });
  await bdd.Then('页面没有脚本报错', async () => { expect(f.errors).toEqual([]); });
  await bdd.Cleanup('玩家点「EXIT COCKPIT」回到控制台', async () => { await f.exitCockpit(); await expect(f.year()).toHaveText('1947'); });
});
