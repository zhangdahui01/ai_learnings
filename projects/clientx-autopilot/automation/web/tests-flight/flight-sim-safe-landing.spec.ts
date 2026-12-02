import { expect, scenario } from '../support/bdd';
import { Flight } from '../pages/flight';

scenario('flight-sim-safe-landing', async ({ page, bdd }) => {
  const f = new Flight(page);
  await bdd.Given('驾驶舱已打开（测试模式：时间加速，规则不变）', async () => { await f.open({ query: 'test=1' }); await f.openCockpit(); });
  await bdd.When('侧风出现后，玩家点「1」，再按住 A 直到机翼回正', async () => {
    await f.waitFor('issue1'); await expect.poll(() => f.state<number>('roll')).toBeGreaterThan(8);
    await f.press('1'); await f.holdUntil('a', async () => (await f.state('issue1')) === 'solved'); });
  await bdd.When('掉速度出现后，玩家点「2」和「3」', async () => {
    await f.waitFor('issue2'); await f.press('2'); await f.press('3'); await f.waitFor('issue2', 'solved'); });
  await bdd.When('机头上翘后，玩家按住 S 直到机头放平', async () => {
    await f.waitFor('issue3'); await expect.poll(() => f.state<number>('pitch')).toBeGreaterThan(8);
    await f.holdUntil('s', async () => (await f.state('issue3')) === 'solved'); });
  await bdd.Then('着陆结果显示「Safe Touchdown!」', async () => {
    await expect(f.debrief()).toBeVisible({ timeout: 120_000 }); await expect(page.locator('#debrief-title')).toHaveText('Safe Touchdown!'); });
  await bdd.Then('右上角显示「LANDED SAFELY」', async () => { await expect(f.pill()).toHaveText('LANDED SAFELY'); });
});
