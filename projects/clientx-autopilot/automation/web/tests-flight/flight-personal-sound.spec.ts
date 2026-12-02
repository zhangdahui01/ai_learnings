import { expect, scenario } from '../support/bdd';
import { Flight } from '../pages/flight';

scenario('flight-personal-sound', async ({ page, bdd }) => {
  const f = new Flight(page);
  const paper = () => page.frameLocator('#personal-frame');
  await bdd.Given('控制台在托管环境中打开，玩家在 1903 年点「BEGIN FLIGHT」进入报纸页面', async () => {
    await f.open({ hosted: true }); await f.beginFlight();
    await expect(paper().getByRole('heading', { name: 'The Wright Brothers' })).toBeVisible({ timeout: 30_000 }); });
  await bdd.When('玩家在报纸页面上点一下', async () => { await paper().getByRole('heading', { name: 'The Wright Brothers' }).click(); });
  await bdd.Then('作坊环境音开始播放', async () => {
    const frame = page.frame({ url: /about:srcdoc/ })!;
    await expect.poll(async () => {
      await paper().getByRole('heading', { name: 'The Wright Brothers' }).click();   // the page retries playback on every click
      return frame.evaluate(() => { const a = (window as any).eval('ambience'); return !a.paused && a.currentTime > 0; });
    }, { timeout: 30_000, intervals: [1000] }).toBe(true); });
});
