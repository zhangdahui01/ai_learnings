import { expect, scenario } from '../support/bdd';
import { Flight } from '../pages/flight';

const ERAS: [string, string][] = [['1914', 'Scout biplane'], ['1947', 'Piston fighter'], ['1969', 'Jet airliner'], ['2026', 'Lunar lander']];

scenario('flight-era-cockpits', async ({ page, bdd }) => {
  const f = new Flight(page);
  const seen: Record<string, { aircraft: string; picture: boolean }> = {};
  await bdd.Given('控制台已打开', async () => { await f.open({ query: 'test=1' }); });
  await bdd.When('玩家依次在 1914、1947、1969、2026 年点「BEGIN FLIGHT」，看完画面再退出', async () => {
    for (const [year] of ERAS) {
      await f.goToYear(year); await f.beginFlight();
      await expect(page.locator('#sim-era')).toHaveText(year);
      await expect.poll(() => f.state<number>('time'), { timeout: 60_000 }).toBeGreaterThan(0);
      seen[year] = { aircraft: (await f.aircraft().textContent()) || '', picture: await f.canvasHasPicture() };
      await f.exitCockpit();
    }
  });
  await bdd.Then('四个年代依次是「Scout biplane」「Piston fighter」「Jet airliner」「Lunar lander」，3D 画面都不是空白', async () => {
    for (const [year, aircraft] of ERAS) expect(seen[year], year).toEqual({ aircraft, picture: true }); });
  await bdd.Then('页面没有脚本报错', async () => { expect(f.errors).toEqual([]); });
});
