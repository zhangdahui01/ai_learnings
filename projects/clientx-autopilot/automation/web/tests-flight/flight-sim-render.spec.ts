import { expect, scenario } from '../support/bdd';
import { Flight } from '../pages/flight';

scenario('flight-sim-render', async ({ page, bdd }) => {
  const f = new Flight(page);
  await bdd.Given('控制台已打开', async () => { await f.open(); });
  await bdd.When('玩家点「PILOT 1930s BIPLANE」', async () => { await f.openCockpit(); });
  await bdd.Then('驾驶舱的 3D 画面渲染出来，不是空白', async () => { await expect.poll(() => f.canvasHasPicture(), { timeout: 60_000 }).toBe(true); });
  await bdd.Then('左下角显示高度「123 m」和速度「34 km/h」', async () => {
    await expect(page.locator('#hud-alt')).toHaveText(/^12\d m$/); await expect(page.locator('#hud-spd')).toHaveText(/^3[3-5] km\/h$/); });
  await bdd.Then('页面没有脚本报错', async () => { expect(f.errors).toEqual([]); });
  await bdd.Cleanup('玩家按 Esc 退出驾驶舱', async () => { await f.press('Escape'); await expect(page.locator('#sim-overlay')).toBeHidden(); });
});
