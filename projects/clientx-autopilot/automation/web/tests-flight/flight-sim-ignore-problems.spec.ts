import { expect, scenario } from '../support/bdd';
import { Flight } from '../pages/flight';

scenario('flight-sim-ignore-problems', async ({ page, bdd }) => {
  const f = new Flight(page);
  await bdd.Given('驾驶舱已打开（测试模式：时间加速，规则不变）', async () => { await f.open({ query: 'test=1' }); await f.openCockpit(); });
  await bdd.When('玩家一直不操作，直到落地', async () => { await expect(f.debrief()).toBeVisible({ timeout: 240_000 }); });
  await bdd.Then('着陆结果显示「Rough Landing」', async () => { await expect(page.locator('#debrief-title')).toHaveText('Rough Landing'); });
  await bdd.Then('原因写着「only 0/3 problems were fixed」', async () => { await expect(page.locator('#debrief-text')).toContainText('only 0/3 problems were fixed'); });
});
