import { expect, scenario } from '../support/bdd';
import { Flight } from '../pages/flight';

scenario('flight-moon-landing', async ({ page, bdd }) => {
  const f = new Flight(page);
  await bdd.Given('控制台已打开（测试模式：时间加速，规则不变），在 2026 年点「BEGIN FLIGHT」', async () => {
    await f.open({ query: 'test=1' }); await f.goToYear('2026'); await f.beginFlight(); await expect(f.aircraft()).toHaveText('Lunar lander'); });
  await bdd.When('巡航下降结束，登月舱进入进近阶段', async () => {
    await expect.poll(() => f.state('phase'), { timeout: 180_000, intervals: [500] }).toBe('approach'); });
  await bdd.When('侧向漂移出现后，玩家点「1」，再按住 A 直到机身回正', async () => { await f.clearCrosswind(); });
  await bdd.When('下降发动机出问题后，玩家点「2」和「3」', async () => { await f.clearEnginePower(); });
  await bdd.When('机头上翘后，玩家按住 S 直到机头放平', async () => { await f.clearPitchUp(); });
  await bdd.Then('着陆结果显示「Safe Touchdown!」，着陆报告写着「Mare Tranquillitatis」', async () => {
    await expect(f.debrief()).toBeVisible({ timeout: 120_000 }); await expect(page.locator('#debrief-title')).toHaveText('Safe Touchdown!');
    await expect(page.locator('#debrief-eyebrow')).toContainText('Mare Tranquillitatis'); });
  await bdd.Then('右上角显示「LANDED SAFELY」', async () => { await expect(f.pill()).toHaveText('LANDED SAFELY'); });
});
