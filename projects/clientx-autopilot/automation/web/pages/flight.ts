/**
 * Page object for the Wright Flight console + 1930s biplane landing game.
 *
 * The app is a folder of static files (FLIGHT_DIR). Every request goes to a virtual origin that this
 * page object answers from disk, so no server process is needed. `hosted: true` reproduces the
 * restrictions of the claude.ai artifact host that the page is published on: media may only come from
 * blob:/data: URLs. The game's own state is read through its globals (sim, currentTrack, slider).
 */
import { expect, type Page } from '@playwright/test';
import * as fs from 'fs';
import * as path from 'path';
import { strict, by } from '../support/strict';

const ORIGIN = 'https://flight.test';
const APP_DIR = process.env.FLIGHT_DIR || path.join(__dirname, '..', '..', '..', '..', 'wright-flight', 'app');
const THREE = path.join(__dirname, '..', 'node_modules', 'three-160', 'build', 'three.min.js');
const MIME: Record<string, string> = { '.html': 'text/html; charset=utf-8', '.png': 'image/png', '.jpg': 'image/jpeg', '.svg': 'image/svg+xml',
  '.mp3': 'audio/mpeg', '.wav': 'audio/wav', '.js': 'application/javascript' };
/** Content-Security-Policy that matches the artifact host's rules for media. */
export const HOSTED_CSP = "media-src data: blob:";

export class Flight {
  readonly errors: string[] = [];
  readonly page: Page;
  constructor(page: Page) { this.page = page; }

  async open(opts: { hosted?: boolean; query?: string } = {}) {
    this.page.on('pageerror', e => this.errors.push(String(e)));
    await this.page.route('**/*', async route => {
      const u = route.request().url();
      if (u.includes('three.min.js')) return route.fulfill({ path: THREE, contentType: 'application/javascript' });
      if (!u.startsWith(ORIGIN)) return route.abort();
      const rel = decodeURIComponent(new URL(u).pathname).replace(/^\/$/, '/wright-flight.html').slice(1);
      const file = path.join(APP_DIR, rel);
      if (!fs.existsSync(file)) return route.fulfill({ status: 404, body: 'not found' });
      const headers: Record<string, string> = { 'content-type': MIME[path.extname(file)] || 'application/octet-stream' };
      if (opts.hosted && file.endsWith('.html')) headers['content-security-policy'] = HOSTED_CSP;
      return route.fulfill({ status: 200, headers, body: fs.readFileSync(file) });
    });
    await this.page.goto(`${ORIGIN}/wright-flight.html${opts.query ? '?' + opts.query : ''}`);
    await expect(this.page.locator('#year')).toBeVisible();
  }

  private one(name: string, role: 'button', label: RegExp, css: string) { return strict(name, [by.role(this.page, role, label), by.css(this.page, css)]); }
  async climb() { await (await this.one('climb', 'button', /CLIMB/, '#up')).click(); await this.waitIdle(); }
  async descend() { await (await this.one('descend', 'button', /DESCEND/, '#down')).click(); await this.waitIdle(); }
  /** Altitude changes are animated and ignore clicks until they finish. */
  async waitIdle() { await expect.poll(() => this.page.evaluate(() => (window as any).eval('moving'))).toBe(false); }
  async goToYear(year: string) {
    for (let i = 0; i < 5 && (await this.page.locator('#year').textContent()) !== year; i++) await this.climb();
    await expect(this.page.locator('#year')).toHaveText(year);
  }
  year() { return this.page.locator('#year'); }
  altitude() { return this.page.locator('#height'); }
  climbButton() { return this.page.locator('#up'); }
  descendButton() { return this.page.locator('#down'); }

  async turnSoundOn() {
    await (await this.one('settings', 'button', /SETTINGS/, '#settings')).click();
    await (await this.one('sound', 'button', /TURN SOUND ON/, '#sound-toggle')).click();
  }
  soundMessage() { return this.page.locator('#sound-message'); }
  musicPlaying() { return this.page.evaluate(() => { const t = (window as any).eval('currentTrack'); return !!t && !t.paused && t.currentTime > 0; }); }

  async beginFlight() { await (await this.one('begin', 'button', /BEGIN FLIGHT/, '#start')).click(); }

  // ---- cockpit game ----
  async openCockpit() {
    await (await this.one('pilot', 'button', /PILOT 1930s BIPLANE/, '#sim-open')).click();
    await expect(this.page.locator('#sim-overlay')).toBeVisible();
    await expect.poll(() => this.state('time')).toBeGreaterThan(0);
  }
  state<T = any>(key: string): Promise<T> { return this.page.evaluate(k => (window as any).eval('sim')?.[k], key); }
  /** Wait (in game time) until a problem appears. */
  async waitFor(issue: 'issue1' | 'issue2' | 'issue3', status = 'active') {
    await expect.poll(() => this.state(issue), { timeout: 120_000, intervals: [200] }).toBe(status);
  }
  /** Hold a key until a condition on the game state holds, then let go. */
  async holdUntil(key: string, done: () => Promise<boolean>, ms = 120_000) {
    await this.page.keyboard.down(key);
    try { await expect.poll(done, { timeout: ms, intervals: [100] }).toBe(true); }
    finally { await this.page.keyboard.up(key); }
  }
  async press(key: string) { await this.page.keyboard.press(key); }
  aircraft() { return this.page.locator('#sim-aircraft'); }
  async exitCockpit() { await (await this.one('exit', 'button', /EXIT COCKPIT/, '#sim-exit')).click(); await expect(this.page.locator('#sim-overlay')).toBeHidden(); }
  /** The three faults, handled the way the on-screen checklist says. */
  async clearCrosswind() {
    await this.waitFor('issue1'); await expect.poll(() => this.state<number>('roll'), { timeout: 60_000 }).toBeGreaterThan(8);
    await this.press('1'); await this.holdUntil('a', async () => (await this.state('issue1')) === 'solved');
  }
  async clearEnginePower() { await this.waitFor('issue2'); await this.press('2'); await this.press('3'); await this.waitFor('issue2', 'solved'); }
  async clearPitchUp() {
    await this.waitFor('issue3'); await expect.poll(() => this.state<number>('pitch'), { timeout: 60_000 }).toBeGreaterThan(8);
    await this.holdUntil('s', async () => (await this.state('issue3')) === 'solved');
  }
  debrief() { return this.page.locator('#sim-debrief'); }
  pill() { return this.page.locator('#sim-pill'); }
  /** True when the WebGL canvas shows a picture, not a blank or single-colour frame: draws one frame and samples a grid of pixels. */
  async canvasHasPicture() {
    return this.page.evaluate(() => {
      const ev = (window as any).eval; const r = ev('renderer'); if (!r) return false;
      r.clear(); r.render(ev('worldScene'), ev('worldCam')); r.clearDepth(); r.render(ev('cockpitScene'), ev('cockpitCam'));
      const gl = r.getContext(), w = gl.drawingBufferWidth, h = gl.drawingBufferHeight, px = new Uint8Array(4), seen = new Set<string>(), lum: number[] = [];
      for (let i = 1; i < 12; i++) for (let j = 1; j < 12; j++) {
        gl.readPixels(Math.floor(w * i / 12), Math.floor(h * j / 12), 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px);
        seen.add(`${px[0] >> 3},${px[1] >> 3},${px[2] >> 3}`); lum.push(px[0] * .3 + px[1] * .59 + px[2] * .11);
      }
      const mean = lum.reduce((a, b) => a + b, 0) / lum.length, sd = Math.sqrt(lum.reduce((a, b) => a + (b - mean) ** 2, 0) / lum.length);
      // A failed or empty frame is one flat colour; a real scene (even the mostly-black Moon sky) has many colours and strong contrast.
      return seen.size >= 10 && sd > 20;
    });
  }
}
