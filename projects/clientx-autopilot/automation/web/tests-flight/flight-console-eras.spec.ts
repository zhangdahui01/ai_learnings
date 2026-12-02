import { expect, scenario } from '../support/bdd';
import { Flight } from '../pages/flight';

scenario('flight-console-eras', async ({ page, bdd }) => {
  const f = new Flight(page);
  await bdd.Given('控制台已打开，停在 1903 年', async () => { await f.open(); await expect(f.year()).toHaveText('1903'); });
  await bdd.When('玩家连续点 4 次「▲ CLIMB」', async () => { for (let i = 0; i < 4; i++) await f.climb(); });
  await bdd.Then('年份显示 2026，下方显示「Distance from Earth: 384,400 km」', async () => {
    await expect(f.year()).toHaveText('2026'); await expect(f.altitude()).toHaveText('Distance from Earth: 384,400 km'); });
  await bdd.Then('「▲ CLIMB」变灰不能再点', async () => { await expect(f.climbButton()).toBeDisabled(); });
  await bdd.Then('页面没有脚本报错', async () => { expect(f.errors).toEqual([]); });
  await bdd.Cleanup('玩家连续点 4 次「▼ DESCEND」回到 1903 年', async () => {
    for (let i = 0; i < 4; i++) await f.descend(); await expect(f.year()).toHaveText('1903'); await expect(f.descendButton()).toBeDisabled(); });
});
