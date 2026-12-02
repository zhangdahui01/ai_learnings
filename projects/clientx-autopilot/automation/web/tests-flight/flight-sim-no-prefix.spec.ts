import { expect, scenario } from '../support/bdd';
import { Flight } from '../pages/flight';

scenario('flight-sim-no-prefix', async ({ page, bdd }) => {
  const f = new Flight(page);
  await bdd.Given('驾驶舱已打开（测试模式：时间加速，规则不变）', async () => { await f.open({ query: 'test=1' }); await f.openCockpit(); });
  await bdd.When('玩家在任何故障出现前就点了「1」「2」「3」', async () => {
    expect(await f.state('issue1')).toBe('pending'); await f.press('1'); await f.press('2'); await f.press('3'); });
  await bdd.Then('三个修理按钮都没有变成已生效', async () => {
    for (const id of ['#btn-rudder', '#btn-oil', '#btn-chain']) await expect(page.locator(id)).not.toHaveClass(/\bactive\b/); });
  await bdd.Then('侧风和掉速度出现后都没有被自动算作修好', async () => {
    await f.waitFor('issue2'); await page.waitForTimeout(1500);
    expect(await f.state('issue1')).toBe('active'); expect(await f.state('issue2')).toBe('active'); });
});
