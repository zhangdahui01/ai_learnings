import { expect, scenario } from '../support/bdd';
import { Flight } from '../pages/flight';

scenario('flight-sound-on', async ({ page, bdd }) => {
  const f = new Flight(page);
  await bdd.Given('控制台在托管环境中打开（媒体只允许 blob: 和 data: 地址）', async () => { await f.open({ hosted: true }); });
  await bdd.When('玩家打开设置并点「TURN SOUND ON」', async () => { await f.turnSoundOn(); });
  await bdd.Then('背景音乐开始播放', async () => { await expect.poll(() => f.musicPlaying(), { timeout: 30_000 }).toBe(true); });
  await bdd.Then('设置面板显示「Sound is on」，不显示「Audio unavailable」', async () => { await expect(f.soundMessage()).toHaveText('Sound is on'); });
});
